def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base, n_slots=5):
    return pd.DataFrame(
        {k: _numeric_col(df, f"{base}_s{k}") for k in range(1, n_slots + 1)},
        index=df.index,
    )


def _slot_arrays(slots):
    Y = slots.values.astype(float)
    mask = ~np.isnan(Y)
    Y0 = np.where(mask, Y, 0.0)
    return Y, mask, Y0


def _trend_slope_ratio(slots):
    _, mask, Y0 = _slot_arrays(slots)
    k = slots.shape[1]
    t = -np.arange(1, k + 1, dtype=float)
    n = mask.sum(axis=1).astype(float)
    Sy = Y0.sum(axis=1)
    St = (mask * t).sum(axis=1)
    Sty = (Y0 * t).sum(axis=1)
    Stt = (mask * t ** 2).sum(axis=1)
    num = n * Sty - St * Sy
    den = n * Stt - St ** 2
    valid_den = np.where((n >= 2) & (den != 0), den, np.nan)
    slope = num / valid_den
    mean = np.where(n > 0, Sy / np.where(n > 0, n, 1.0), np.nan)
    mean = np.where(mean == 0, np.nan, mean)
    return pd.Series(slope / mean, index=slots.index)


def _cv_observed(slots):
    _, mask, Y0 = _slot_arrays(slots)
    n = mask.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, np.nan)
    Sy = Y0.sum(axis=1)
    mu = Sy / n_safe
    var = (mask * (Y0 - mu[:, None]) ** 2).sum(axis=1) / n_safe
    sd = np.sqrt(var)
    mu_safe = np.where((n >= 2) & (mu != 0), mu, np.nan)
    res = np.where(n >= 2, sd, np.nan) / mu_safe
    return pd.Series(res, index=slots.index)


def _recent_delta(slots):
    s1 = slots.iloc[:, 0]
    return s1 - slots.mean(axis=1, skipna=True)


def _history_rank_pct(slots):
    Y, mask, Y0 = _slot_arrays(slots)
    anchor_mask = mask[:, 0]
    anchor = np.where(anchor_mask, Y0[:, 0], 0.0)
    le = mask & (Y0 <= anchor[:, None])
    count = le.sum(axis=1).astype(float)
    denom = mask.sum(axis=1).astype(float)
    valid = anchor_mask & (denom >= 2)
    res = np.where(valid, count / np.where(denom > 0, denom, 1.0), np.nan)
    return pd.Series(res, index=slots.index)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # Vertical pass accuracy slots
    vp = _slot_frame(df, "Accurate vertical passes, %")
    out["vertical_pass_accuracy_recent_delta"] = _recent_delta(vp)
    out["vertical_pass_accuracy_trend_slope"] = _trend_slope_ratio(vp)
    out["vertical_pass_accuracy_history_percentile"] = _history_rank_pct(vp)

    # Completed vertical passes per 90 (latest season)
    vp90_s1 = _numeric_col(df, "Vertical passes per 90_s1")
    vp_acc_s1 = _numeric_col(df, "Accurate vertical passes, %_s1")
    out["completed_vertical_passes_per_90_s1"] = vp90_s1 * vp_acc_s1 / 100.0

    # Overall pass accuracy slots
    pa = _slot_frame(df, "Accurate passes, %")
    out["pass_accuracy_dispersion_observed"] = _cv_observed(pa)
    out["pass_accuracy_recent_delta"] = _recent_delta(pa)

    # Step-adjusted vertical pass accuracy
    tier_s1 = _numeric_col(df, "tier_s1")
    tier_d = _numeric_col(df, "tier_d")
    out["vertical_pass_accuracy_step_adjusted_s1"] = (tier_s1 - tier_d) * vp_acc_s1 / 100.0

    # Log-transformed crosses
    crosses_s1 = _numeric_col(df, "Crosses per 90_s1")
    out["log1p_crosses_per_90_s1"] = np.log1p(crosses_s1.where(crosses_s1 > -1))

    # Successful defensive actions percentile
    sda = _slot_frame(df, "Successful defensive actions per 90")
    out["succ_def_actions_recent_percentile"] = _history_rank_pct(sda)

    return out