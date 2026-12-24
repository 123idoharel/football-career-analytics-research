def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _safe_div(num, den):
    num = pd.Series(num).astype(float)
    den = pd.Series(den).astype(float)
    den_safe = den.where(den != 0, np.nan)
    result = num / den_safe
    return result.replace([np.inf, -np.inf], np.nan)


def _vertical_slot_matrix(df):
    cols = [f"Accurate vertical passes, %_s{k}" for k in range(1, 6)]
    arrays = []
    for col in cols:
        s = _safe_numeric(df, col)
        if s is None:
            s = _nan_series(df.index)
        arrays.append(s.values)
    return np.column_stack(arrays)  # shape (n_rows, 5), column k-1 corresponds to slot k


def derive_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    vp90_s1 = _safe_numeric(df, "Vertical passes per 90_s1")
    vacc_s1 = _safe_numeric(df, "Accurate vertical passes, %_s1")
    bp90_s1 = _safe_numeric(df, "Passes to penalty area per 90_s1")
    bacc_s1 = _safe_numeric(df, "Accurate passes to penalty area, %_s1")
    tier_s1 = _safe_numeric(df, "tier_s1")
    tier_d = _safe_numeric(df, "tier_d")
    club_tier_s1 = _safe_numeric(df, "club_tier_s1")
    club_tier_d = _safe_numeric(df, "club_tier_d")

    # 1. vertical_completions_per_90_s1
    if vp90_s1 is not None and vacc_s1 is not None:
        out["vertical_completions_per_90_s1"] = vp90_s1 * vacc_s1 / 100.0
    else:
        out["vertical_completions_per_90_s1"] = _nan_series(idx)

    # Slot matrix for multi-season features
    Y = _vertical_slot_matrix(df)
    obs = ~np.isnan(Y)
    n = obs.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)
    ts = -np.arange(1, 6, dtype=float)
    X = np.broadcast_to(ts, Y.shape)
    Y0 = np.where(obs, Y, 0.0)
    X0 = np.where(obs, X, 0.0)

    # 2. vertical_accuracy_trend_slope_observed (least squares slope, closed form)
    sx = X0.sum(axis=1)
    sy = Y0.sum(axis=1)
    sxx = (X0 * X0).sum(axis=1)
    sxy = (X0 * Y0).sum(axis=1)
    denom = n * sxx - sx * sx
    num = n * sxy - sx * sy
    slope_valid = (n >= 2) & (denom != 0)
    slope = np.where(slope_valid, num / np.where(denom != 0, denom, 1.0), np.nan)
    out["vertical_accuracy_trend_slope_observed"] = pd.Series(slope, index=idx, dtype=float)

    # 3. vertical_accuracy_peak_ratio_s1
    maxv = np.where(obs, Y, -np.inf).max(axis=1)
    s1 = Y[:, 0]
    peak_valid = (~np.isnan(s1)) & np.isfinite(maxv) & (maxv > 0)
    peak_ratio = np.where(peak_valid, s1 / np.where(peak_valid, maxv, 1.0), np.nan)
    out["vertical_accuracy_peak_ratio_s1"] = pd.Series(peak_ratio, index=idx, dtype=float)

    # 4. vertical_accuracy_cv_observed (ddof=0)
    mean = Y0.sum(axis=1) / n_safe
    mean_sq_dev = np.where(obs, (Y - mean[:, None]) ** 2, 0.0).sum(axis=1)
    std = np.sqrt(mean_sq_dev / n_safe)
    cv_valid = (n >= 2) & (mean != 0)
    cv = np.where(cv_valid, std / np.where(mean != 0, mean, 1.0), np.nan)
    out["vertical_accuracy_cv_observed"] = pd.Series(cv, index=idx, dtype=float)

    # 5. step_adjusted_vertical_completions_s1
    if all(s is not None for s in [tier_s1, tier_d, vp90_s1, vacc_s1]):
        out["step_adjusted_vertical_completions_s1"] = (
            (tier_s1 - tier_d) * vp90_s1 * vacc_s1 / 10000.0
        )
    else:
        out["step_adjusted_vertical_completions_s1"] = _nan_series(idx)

    # 6. club_tier_step_vertical_accuracy_s1
    if all(s is not None for s in [club_tier_s1, club_tier_d, vacc_s1]):
        out["club_tier_step_vertical_accuracy_s1"] = (
            (club_tier_s1 - club_tier_d) * vacc_s1 / 100.0
        )
    else:
        out["club_tier_step_vertical_accuracy_s1"] = _nan_series(idx)

    # 7. box_pass_completions_per_90_s1
    if bp90_s1 is not None and bacc_s1 is not None:
        out["box_pass_completions_per_90_s1"] = bp90_s1 * bacc_s1 / 100.0
    else:
        out["box_pass_completions_per_90_s1"] = _nan_series(idx)

    return out[[
        "vertical_completions_per_90_s1",
        "vertical_accuracy_trend_slope_observed",
        "vertical_accuracy_peak_ratio_s1",
        "vertical_accuracy_cv_observed",
        "step_adjusted_vertical_completions_s1",
        "club_tier_step_vertical_accuracy_s1",
        "box_pass_completions_per_90_s1",
    ]]