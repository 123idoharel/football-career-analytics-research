_SLOTS = [1, 2, 3, 4, 5]


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, template):
    cols = [template.format(k) for k in _SLOTS]
    mat = np.full((len(df), len(cols)), np.nan)
    for j, c in enumerate(cols):
        mat[:, j] = _numeric_col(df, c).to_numpy(dtype=float)
    return mat


def _safe_divide(num, den):
    den = den.where(den != 0)
    res = num / den
    return res.replace([np.inf, -np.inf], np.nan)


def _ols_slope_by_row(Y, mask, x):
    """OLS slope of Y on x per row using only masked (observed) entries."""
    n = mask.sum(axis=1)
    nsafe = np.where(n > 0, n, 1)
    xz = np.where(mask, x[None, :], 0.0)
    Yz = np.where(mask, Y, 0.0)
    xb = xz.sum(axis=1) / nsafe
    yb = Yz.sum(axis=1) / nsafe
    dx = np.where(mask, x[None, :] - xb[:, None], 0.0)
    dy = np.where(mask, Yz - yb[:, None], 0.0)
    sxx = (dx * dx).sum(axis=1)
    sxy = (dx * dy).sum(axis=1)
    valid = (n >= 2) & (sxx > 0)
    slope = np.full(Y.shape[0], np.nan)
    slope[valid] = sxy[valid] / sxx[valid]
    return slope


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)
    x_time = -np.array(_SLOTS, dtype=float)

    # 1. defensive_duel_win_rate_trend
    base = [f"Defensive duels won, %_s{k}" for k in _SLOTS]
    if _has_columns(df, base):
        Y = _slot_matrix(df, "Defensive duels won, %_s{}")
        mask = ~np.isnan(Y)
        out["defensive_duel_win_rate_trend"] = _ols_slope_by_row(Y, mask, x_time)
    else:
        out["defensive_duel_win_rate_trend"] = np.nan

    # 2. tier_relative_defensive_output_s1
    base = ["Successful defensive actions per 90_s1", "tier_s1"]
    if _has_columns(df, base):
        perf = _numeric_col(df, "Successful defensive actions per 90_s1")
        tier = _numeric_col(df, "tier_s1")
        group_mean = perf.groupby(tier).transform("mean")
        out["tier_relative_defensive_output_s1"] = perf - group_mean
    else:
        out["tier_relative_defensive_output_s1"] = np.nan

    # 3. successful_progressive_passes_per90_s1
    base = ["Accurate progressive passes, %_s1", "Progressive passes per 90_s1"]
    if _has_columns(df, base):
        pp90 = _numeric_col(df, "Progressive passes per 90_s1")
        acc = _numeric_col(df, "Accurate progressive passes, %_s1")
        out["successful_progressive_passes_per90_s1"] = pp90 * acc / 100.0
    else:
        out["successful_progressive_passes_per90_s1"] = np.nan

    # 4. availability_ratio_s1
    base = ["minutes_s1", "inj_days_out_s1"]
    if _has_columns(df, base):
        minutes = _numeric_col(df, "minutes_s1")
        inj = _numeric_col(df, "inj_days_out_s1")
        out["availability_ratio_s1"] = _safe_divide(minutes, minutes + inj)
    else:
        out["availability_ratio_s1"] = np.nan

    # 5. interception_consistency_cv
    base = [f"PAdj Interceptions_s{k}" for k in _SLOTS]
    if _has_columns(df, base):
        Y = _slot_matrix(df, "PAdj Interceptions_s{}")
        mask = ~np.isnan(Y)
        n = mask.sum(axis=1)
        nsafe = np.where(n > 0, n, 1)
        Yz = np.where(mask, Y, 0.0)
        m = Yz.sum(axis=1) / nsafe
        dev = np.where(mask, Yz - m[:, None], 0.0)
        var = (dev * dev).sum(axis=1) / np.where(n > 1, n - 1, 1)
        sd = np.sqrt(var)
        valid = (n >= 2) & (m > 0)
        cv = np.full(len(df), np.nan)
        cv[valid] = sd[valid] / m[valid]
        out["interception_consistency_cv"] = cv
    else:
        out["interception_consistency_cv"] = np.nan

    # 6. tier_movement_s2_to_s1
    base = ["tier_s1", "tier_s2"]
    if _has_columns(df, base):
        out["tier_movement_s2_to_s1"] = _numeric_col(df, "tier_s2") - _numeric_col(df, "tier_s1")
    else:
        out["tier_movement_s2_to_s1"] = np.nan

    # 7. valuation_to_last_fee_ratio_s1
    base = ["mv_start_eur_s1", "tm_prior_last_paid_fee_eur_s1"]
    if _has_columns(df, base):
        mv = _numeric_col(df, "mv_start_eur_s1")
        fee = _numeric_col(df, "tm_prior_last_paid_fee_eur_s1")
        out["valuation_to_last_fee_ratio_s1"] = _safe_divide(mv, fee)
    else:
        out["valuation_to_last_fee_ratio_s1"] = np.nan

    # 8. aerial_wins_per90_s1
    base = ["Aerial duels per 90_s1", "Aerial duels won, %_s1"]
    if _has_columns(df, base):
        apr = _numeric_col(df, "Aerial duels per 90_s1")
        awp = _numeric_col(df, "Aerial duels won, %_s1")
        out["aerial_wins_per90_s1"] = apr * awp / 100.0
    else:
        out["aerial_wins_per90_s1"] = np.nan

    # 9. mean_injury_days_out_observed
    base = [f"inj_days_out_s{k}" for k in _SLOTS]
    if _has_columns(df, base):
        Y = _slot_matrix(df, "inj_days_out_s{}")
        mask = ~np.isnan(Y)
        n = mask.sum(axis=1)
        total = np.where(mask, Y, 0.0).sum(axis=1)
        mean_inj = np.full(len(df), np.nan)
        valid = n > 0
        mean_inj[valid] = total[valid] / n[valid]
        out["mean_injury_days_out_observed"] = mean_inj
    else:
        out["mean_injury_days_out_observed"] = np.nan

    # 10. defensive_duel_volume_trend
    base = [f"Defensive duels per 90_s{k}" for k in _SLOTS] + \
           [f"Defensive duels won, %_s{k}" for k in _SLOTS]
    if _has_columns(df, base):
        Yv = _slot_matrix(df, "Defensive duels per 90_s{}")
        Yw = _slot_matrix(df, "Defensive duels won, %_s{}")
        mask = (~np.isnan(Yv)) & (~np.isnan(Yw))
        out["defensive_duel_volume_trend"] = _ols_slope_by_row(Yv, mask, x_time)
    else:
        out["defensive_duel_volume_trend"] = np.nan

    return out