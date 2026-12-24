def _col(df, name):
    n = len(df)
    if name not in df.columns:
        return np.full(n, np.nan)
    return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)


def _slots(df, stem, n_slots=5):
    n = len(df)
    Y = np.full((n, n_slots), np.nan)
    for k in range(1, n_slots + 1):
        Y[:, k - 1] = _col(df, f"{stem}_s{k}")
    return Y


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return np.full(len(df), np.nan)


def _slope_feature(df):
    cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    if not _all_present(df, cols):
        return _nan_series(df)
    Y = _slots(df, "Progressive passes per 90")
    M = ~np.isnan(Y)
    t = -np.arange(1, 6, dtype=float)
    Yf = np.where(M, Y, 0.0)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    tbar = (np.where(M, t, 0.0)).sum(axis=1) / cnt_safe
    ybar = Yf.sum(axis=1) / cnt_safe
    dt = np.where(M, t[None, :] - tbar[:, None], 0.0)
    dy = np.where(M, Y - ybar[:, None], 0.0)
    num = (dt * dy).sum(axis=1)
    den = (dt ** 2).sum(axis=1)
    valid = (cnt >= 2) & (den > 0)
    return np.where(valid, num / np.where(den > 0, den, 1.0), np.nan)


def _tier_step_feature(df):
    if not _all_present(df, ["tier_d", "tier_s1"]):
        return _nan_series(df)
    td = _col(df, "tier_d")
    ts1 = _col(df, "tier_s1")
    return td - ts1


def _workload_recency_feature(df):
    cols = [f"minutes_s{k}" for k in range(1, 6)]
    if not _all_present(df, cols):
        return _nan_series(df)
    m = _slots(df, "minutes")
    M = ~np.isnan(m)
    cnt = M.sum(axis=1)
    total = np.where(M, m, 0.0).sum(axis=1)
    mean = total / np.where(cnt > 0, cnt, 1)
    m1 = m[:, 0]
    valid = (~np.isnan(m1)) & (cnt > 0) & (mean != 0)
    return np.where(valid, m1 / np.where(mean != 0, mean, 1.0), np.nan)


def _injury_rate_feature(df):
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    min_cols = [f"minutes_s{k}" for k in range(1, 6)]
    if not _all_present(df, inj_cols + min_cols):
        return _nan_series(df)
    inj = _slots(df, "inj_days_out")
    mins = _slots(df, "minutes")
    both = (~np.isnan(inj)) & (~np.isnan(mins))
    sum_inj = np.where(both, inj, 0.0).sum(axis=1)
    sum_min = np.where(both, mins, 0.0).sum(axis=1)
    valid = both.any(axis=1) & (sum_min != 0)
    return np.where(valid, sum_inj / np.where(sum_min != 0, sum_min, 1.0) * 1000.0, np.nan)


def _successful_prog_passes_feature(df):
    acc_cols = [f"Accurate progressive passes, %_s{k}" for k in range(1, 6)]
    p_cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    if not _all_present(df, acc_cols + p_cols):
        return _nan_series(df)
    acc = _slots(df, "Accurate progressive passes, %")
    p = _slots(df, "Progressive passes per 90")
    both = (~np.isnan(acc)) & (~np.isnan(p))
    vals = np.where(both, acc / 100.0 * p, 0.0)
    cnt = both.sum(axis=1)
    total = vals.sum(axis=1)
    return np.where(cnt > 0, total / np.where(cnt > 0, cnt, 1), np.nan)


def _dribble_consistency_feature(df):
    cols = [f"Successful dribbles, %_s{k}" for k in range(1, 6)]
    if not _all_present(df, cols):
        return _nan_series(df)
    d = _slots(df, "Successful dribbles, %")
    M = ~np.isnan(d)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    mean = np.where(M, d, 0.0).sum(axis=1) / cnt_safe
    sq = np.where(M, (d - mean[:, None]) ** 2, 0.0).sum(axis=1)
    var = sq / cnt_safe
    valid = cnt >= 2
    return np.where(valid, np.sqrt(np.where(valid, var, 0.0)), np.nan)


def _defensive_weighted_feature(df):
    won_cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    vol_cols = [f"Defensive duels per 90_s{k}" for k in range(1, 6)]
    if not _all_present(df, won_cols + vol_cols):
        return _nan_series(df)
    won = _slots(df, "Defensive duels won, %")
    vol = _slots(df, "Defensive duels per 90")
    both = (~np.isnan(won)) & (~np.isnan(vol))
    num = np.where(both, won * vol, 0.0).sum(axis=1)
    den = np.where(both, vol, 0.0).sum(axis=1)
    valid = both.any(axis=1) & (den != 0)
    return np.where(valid, num / np.where(den != 0, den, 1.0), np.nan)


def _xg_xa_change_feature(df):
    cols = ["xG per 90_s1", "xG per 90_s2", "xA per 90_s1", "xA per 90_s2"]
    if not _all_present(df, cols):
        return _nan_series(df)
    xg1 = _col(df, "xG per 90_s1")
    xg2 = _col(df, "xG per 90_s2")
    xa1 = _col(df, "xA per 90_s1")
    xa2 = _col(df, "xA per 90_s2")
    return (xg1 + xa1) - (xg2 + xa2)


def _market_value_log_change_feature(df):
    if not _all_present(df, ["mv_pre_transfer_eur", "mv_season_start_eur_s1"]):
        return _nan_series(df)
    mv = _col(df, "mv_pre_transfer_eur")
    mv0 = _col(df, "mv_season_start_eur_s1")
    valid = (mv > 0) & (mv0 > 0) & np.isfinite(mv) & np.isfinite(mv0)
    safe_mv = np.where(valid, mv, 1.0)
    safe_mv0 = np.where(valid, mv0, 1.0)
    return np.where(valid, np.log(safe_mv / safe_mv0), np.nan)


def _smart_pass_deviation_feature(df):
    cols = [f"Smart passes per 90_s{k}" for k in range(1, 6)]
    if not _all_present(df, cols):
        return _nan_series(df)
    s = _slots(df, "Smart passes per 90")
    s1 = s[:, 0]
    older = s[:, 1:]
    Mo = ~np.isnan(older)
    cnt = Mo.sum(axis=1)
    total = np.where(Mo, older, 0.0).sum(axis=1)
    mean_old = total / np.where(cnt > 0, cnt, 1)
    valid = (~np.isnan(s1)) & (cnt > 0)
    return np.where(valid, s1 - mean_old, np.nan)


def derive_features(df):
    n_index = df.index
    out = pd.DataFrame(index=n_index)
    out["progressive_passes_trend_slope"] = _slope_feature(df)
    out["division_tier_step_on_move"] = _tier_step_feature(df)
    out["workload_recency_ratio"] = _workload_recency_feature(df)
    out["injury_days_per_1000_minutes_history"] = _injury_rate_feature(df)
    out["successful_progressive_passes_per90_history_mean"] = _successful_prog_passes_feature(df)
    out["dribble_success_consistency"] = _dribble_consistency_feature(df)
    out["defensive_duel_win_rate_volume_weighted"] = _defensive_weighted_feature(df)
    out["expected_goal_contribution_change_s1_vs_s2"] = _xg_xa_change_feature(df)
    out["market_value_log_change_into_transfer"] = _market_value_log_change_feature(df)
    out["smart_pass_recent_deviation_from_history"] = _smart_pass_deviation_feature(df)
    return out