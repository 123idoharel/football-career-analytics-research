def _get_numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix, n_slots=5):
    cols = [_get_numeric_series(df, f"{prefix}_s{k}").to_numpy() for k in range(1, n_slots + 1)]
    return np.column_stack(cols)


def _has_any_slot(df, prefix, n_slots=5):
    return any(f"{prefix}_s{k}" in df.columns for k in range(1, n_slots + 1))


def _ols_slope_rows(Y):
    # time index t = -k, so more recent seasons (small k) have larger t
    T = -np.arange(1, Y.shape[1] + 1, dtype=float)
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    Y0 = np.where(M, Y, 0.0)
    n = Mf.sum(axis=1)
    Sx = (Mf * T).sum(axis=1)
    Sy = Y0.sum(axis=1)
    Sxx = (Mf * T * T).sum(axis=1)
    Sxy = (Mf * T * Y0).sum(axis=1)
    denom = n * Sxx - Sx ** 2
    valid = (n >= 2) & (denom > 1e-12)
    denom_safe = np.where(valid, denom, 1.0)
    slope = (n * Sxy - Sx * Sy) / denom_safe
    return np.where(valid, slope, np.nan)


def _safe_ratio(num, den, valid):
    den_safe = np.where(valid, den, 1.0)
    return np.where(valid, num / den_safe, np.nan)


def _compute_save_rate_trend_slope(df):
    prefix = "Save rate, %"
    if not _has_any_slot(df, prefix):
        return pd.Series(np.nan, index=df.index, dtype=float)
    Y = _slot_matrix(df, prefix)
    return pd.Series(_ols_slope_rows(Y), index=df.index, dtype=float)


def _compute_tier_weighted_prevented_goals_mean(df):
    pg = _slot_matrix(df, "Prevented goals per 90")
    tier = _slot_matrix(df, "tier")
    obs = (~np.isnan(pg)) & (~np.isnan(tier))
    w = np.where(obs, 9.0 - tier, 0.0)
    pg0 = np.where(obs, pg, 0.0)
    sum_w = w.sum(axis=1)
    sum_wx = (w * pg0).sum(axis=1)
    valid = sum_w > 0
    return pd.Series(_safe_ratio(sum_wx, sum_w, valid), index=df.index, dtype=float)


def _compute_goals_prevented_share_of_xg_s1(df):
    pg = _get_numeric_series(df, "Prevented goals per 90_s1").to_numpy()
    xg = _get_numeric_series(df, "xG against per 90_s1").to_numpy()
    valid = (~np.isnan(pg)) & (~np.isnan(xg)) & (xg > 0)
    return pd.Series(_safe_ratio(pg, xg, valid), index=df.index, dtype=float)


def _compute_avg_shot_quality_faced_s1(df):
    xg = _get_numeric_series(df, "xG against per 90_s1").to_numpy()
    shots = _get_numeric_series(df, "Shots against per 90_s1").to_numpy()
    valid = (~np.isnan(xg)) & (~np.isnan(shots)) & (shots > 0)
    return pd.Series(_safe_ratio(xg, shots, valid), index=df.index, dtype=float)


def _compute_clean_sheet_rate_consistency_std(df):
    prefix = "clean_sheet_rate"
    if not _has_any_slot(df, prefix):
        return pd.Series(np.nan, index=df.index, dtype=float)
    Y = _slot_matrix(df, prefix)
    M = ~np.isnan(Y)
    n = M.sum(axis=1)
    Y0 = np.where(M, Y, 0.0)
    mean = np.where(n > 0, Y0.sum(axis=1) / np.where(n > 0, n, 1), 0.0)
    ss = (np.where(M, (Y - mean[:, None]) ** 2, 0.0)).sum(axis=1)
    valid = n >= 2
    var = ss / np.where(valid, n - 1, 1.0)
    std = np.sqrt(var)
    return pd.Series(np.where(valid, std, np.nan), index=df.index, dtype=float)


def _compute_playing_time_fraction_mean(df):
    minutes = _slot_matrix(df, "minutes")
    matches = _slot_matrix(df, "matches")
    obs = (~np.isnan(minutes)) & (~np.isnan(matches)) & (matches > 0)
    m_safe = np.where(obs, matches, 1.0)
    frac = np.where(obs, minutes / (m_safe * 90.0), 0.0)
    cnt = obs.sum(axis=1)
    total = frac.sum(axis=1)
    valid = cnt > 0
    return pd.Series(_safe_ratio(total, cnt.astype(float), valid), index=df.index, dtype=float)


def _compute_long_ball_share_accuracy_s1(df):
    lp = _get_numeric_series(df, "Long passes per 90_s1").to_numpy()
    p = _get_numeric_series(df, "Passes per 90_s1").to_numpy()
    acc = _get_numeric_series(df, "Accurate long passes, %_s1").to_numpy()
    valid = (~np.isnan(lp)) & (~np.isnan(p)) & (~np.isnan(acc)) & (p > 0)
    ratio = _safe_ratio(lp, p, valid)
    return pd.Series(ratio * (acc / 100.0), index=df.index, dtype=float)


def _compute_in_season_valuation_momentum_s1(df):
    start = _get_numeric_series(df, "mv_season_start_eur_s1").to_numpy()
    end = _get_numeric_series(df, "mv_season_end_eur_s1").to_numpy()
    valid = (~np.isnan(start)) & (~np.isnan(end)) & (start > 0)
    return pd.Series(_safe_ratio(end, start, valid), index=df.index, dtype=float)


def _compute_league_tier_trajectory_slope(df):
    prefix = "tier"
    if not _has_any_slot(df, prefix):
        return pd.Series(np.nan, index=df.index, dtype=float)
    Y = _slot_matrix(df, prefix)
    return pd.Series(_ols_slope_rows(Y), index=df.index, dtype=float)


def _compute_prevented_goals_mean_observed(df):
    prefix = "Prevented goals per 90"
    if not _has_any_slot(df, prefix):
        return pd.Series(np.nan, index=df.index, dtype=float)
    Y = _slot_matrix(df, prefix)
    M = ~np.isnan(Y)
    n = M.sum(axis=1)
    total = np.where(M, Y, 0.0).sum(axis=1)
    valid = n > 0
    return pd.Series(_safe_ratio(total, n.astype(float), valid), index=df.index, dtype=float)


def derive_features(df):
    out = {}
    out["save_rate_trend_slope"] = _compute_save_rate_trend_slope(df)
    out["tier_weighted_prevented_goals_mean"] = _compute_tier_weighted_prevented_goals_mean(df)
    out["goals_prevented_share_of_xg_s1"] = _compute_goals_prevented_share_of_xg_s1(df)
    out["avg_shot_quality_faced_s1"] = _compute_avg_shot_quality_faced_s1(df)
    out["clean_sheet_rate_consistency_std"] = _compute_clean_sheet_rate_consistency_std(df)
    out["playing_time_fraction_mean"] = _compute_playing_time_fraction_mean(df)
    out["long_ball_share_accuracy_s1"] = _compute_long_ball_share_accuracy_s1(df)
    out["in_season_valuation_momentum_s1"] = _compute_in_season_valuation_momentum_s1(df)
    out["league_tier_trajectory_slope"] = _compute_league_tier_trajectory_slope(df)
    out["prevented_goals_mean_observed"] = _compute_prevented_goals_mean_observed(df)
    return pd.DataFrame(out, index=df.index)