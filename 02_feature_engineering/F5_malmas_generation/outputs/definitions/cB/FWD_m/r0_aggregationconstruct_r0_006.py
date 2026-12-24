def _stack(df, prefix):
    n = len(df)
    arr = np.full((n, 5), np.nan, dtype=float)
    for k in range(1, 6):
        col = f"{prefix}_s{k}"
        if col in df.columns:
            arr[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return arr


def _slope(A):
    n = A.shape[0]
    M = ~np.isnan(A)
    cnt = M.sum(axis=1).astype(float)
    # s5 (oldest) -> -5 ... s1 (newest) -> -1, so a positive slope means rising over time
    x = np.broadcast_to(-np.arange(1, 6, dtype=float), A.shape)
    Y = np.where(M, A, 0.0)
    X0 = np.where(M, x, 0.0)
    mx = np.divide(X0.sum(axis=1), cnt, out=np.full(n, np.nan), where=cnt > 0)
    my = np.divide(Y.sum(axis=1), cnt, out=np.full(n, np.nan), where=cnt > 0)
    dx = np.where(M, x - mx[:, None], 0.0)
    dy = np.where(M, A - my[:, None], 0.0)
    sxy = (dx * dy).sum(axis=1)
    sxx = (dx * dx).sum(axis=1)
    out = np.full(n, np.nan)
    valid = (cnt >= 2) & (sxx > 0)
    np.divide(sxy, sxx, out=out, where=valid)
    return out


def _moments(A):
    n = A.shape[0]
    M = ~np.isnan(A)
    Y = np.where(M, A, 0.0)
    cnt = M.sum(axis=1).astype(float)
    mean = np.divide(Y.sum(axis=1), cnt, out=np.full(n, np.nan), where=cnt > 0)
    dev = np.where(M, A - mean[:, None], 0.0)
    ss = (dev * dev).sum(axis=1)
    var = np.full(n, np.nan)
    np.divide(ss, cnt - 1, out=var, where=cnt >= 2)
    std = np.sqrt(var)
    return cnt, mean, std


def derive_features(df):
    n = len(df)
    idx = df.index
    out = pd.DataFrame(index=idx)

    # 1. xg_per90_trajectory_slope
    xg = _stack(df, "xG per 90")
    out["xg_per90_trajectory_slope"] = pd.Series(_slope(xg), index=idx, dtype="float64")

    # 2. finishing_overperformance_ratio
    goals = _stack(df, "Goals per 90")
    xg_m = _stack(df, "xG per 90")
    both = ~np.isnan(goals) & ~np.isnan(xg_m)
    g_sum = np.where(both, goals, 0.0).sum(axis=1)
    x_sum = np.where(both, xg_m, 0.0).sum(axis=1)
    cnt_both = both.sum(axis=1)
    ratio = np.full(n, np.nan)
    np.divide(g_sum, x_sum, out=ratio, where=(cnt_both >= 1) & (x_sum != 0))
    out["finishing_overperformance_ratio"] = pd.Series(ratio, index=idx, dtype="float64")

    # 3. market_value_log_growth
    mv_end = _stack(df, "mv_end_eur")
    mv_start = _stack(df, "mv_start_eur")
    end_s1 = mv_end[:, 0]
    earliest = np.full(n, np.nan)
    for k in range(5):  # ascending k, so the last assignment is the largest observed k
        earliest = np.where(~np.isnan(mv_start[:, k]), mv_start[:, k], earliest)
    end0 = np.nan_to_num(end_s1, nan=0.0)
    early0 = np.nan_to_num(earliest, nan=0.0)
    valid_mv = (end0 > 0) & (early0 > 0)
    growth = np.where(
        valid_mv,
        np.log(np.where(valid_mv, end0, 1.0)) - np.log(np.where(valid_mv, early0, 1.0)),
        np.nan,
    )
    out["market_value_log_growth"] = pd.Series(growth, index=idx, dtype="float64")

    # 4. offensive_duel_success_trend
    duel = _stack(df, "Offensive duels won, %")
    out["offensive_duel_success_trend"] = pd.Series(_slope(duel), index=idx, dtype="float64")

    # 5. progressive_pass_share_mean
    prog = _stack(df, "Progressive passes per 90")
    passes = _stack(df, "Passes per 90")
    base = ~np.isnan(prog) & ~np.isnan(passes)
    p0 = np.nan_to_num(prog, nan=0.0)
    t0 = np.nan_to_num(passes, nan=0.0)
    valid_pp = base & (t0 > 0)
    ratios = np.divide(p0, t0, out=np.zeros_like(p0), where=valid_pp)
    cnt_pp = valid_pp.sum(axis=1)
    share = np.full(n, np.nan)
    np.divide(ratios.sum(axis=1), cnt_pp, out=share, where=cnt_pp > 0)
    out["progressive_pass_share_mean"] = pd.Series(share, index=idx, dtype="float64")

    # 6. xa_per90_career_mean
    xa = _stack(df, "xA per 90")
    _, xa_mean, _ = _moments(xa)
    out["xa_per90_career_mean"] = pd.Series(xa_mean, index=idx, dtype="float64")

    # 7. minutes_workload_cv
    minutes = _stack(df, "minutes")
    m_cnt, m_mean, m_std = _moments(minutes)
    cv = np.full(n, np.nan)
    valid_cv = (m_cnt >= 2) & ~np.isnan(m_std) & ~np.isnan(m_mean)
    valid_cv = valid_cv & (np.nan_to_num(m_mean, nan=0.0) != 0)
    np.divide(m_std, m_mean, out=cv, where=valid_cv)
    out["minutes_workload_cv"] = pd.Series(cv, index=idx, dtype="float64")

    # 8. league_tier_shift_vs_history
    tier = _stack(df, "tier")
    tier1 = tier[:, 0]
    older = tier[:, 1:]
    older_mask = ~np.isnan(older)
    older_cnt = older_mask.sum(axis=1)
    older_sum = np.where(older_mask, older, 0.0).sum(axis=1)
    older_mean = np.full(n, np.nan)
    np.divide(older_sum, older_cnt, out=older_mean, where=older_cnt > 0)
    shift = np.full(n, np.nan)
    valid_tier = (~np.isnan(tier1)) & (older_cnt >= 1)
    np.subtract(older_mean, tier1, out=shift, where=valid_tier)
    out["league_tier_shift_vs_history"] = pd.Series(shift, index=idx, dtype="float64")

    # 9. dribble_success_consistency
    drib = _stack(df, "Successful dribbles, %")
    _, _, d_std = _moments(drib)
    out["dribble_success_consistency"] = pd.Series(d_std, index=idx, dtype="float64")

    # 10. injury_days_mean_per_observed_season
    inj = _stack(df, "inj_days_out")
    _, inj_mean, _ = _moments(inj)
    out["injury_days_mean_per_observed_season"] = pd.Series(inj_mean, index=idx, dtype="float64")

    return out