def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _mean_older(s2, s3, s4, s5):
    stacked = pd.concat([s2, s3, s4, s5], axis=1)
    return stacked.mean(axis=1, skipna=True)


def _max_slots(s1, s2, s3, s4, s5):
    stacked = pd.concat([s1, s2, s3, s4, s5], axis=1)
    return stacked.max(axis=1, skipna=True)


def _slope_passes(s1, s2, s3, s4, s5):
    Y = np.column_stack([
        s1.to_numpy(dtype=float),
        s2.to_numpy(dtype=float),
        s3.to_numpy(dtype=float),
        s4.to_numpy(dtype=float),
        s5.to_numpy(dtype=float),
    ])
    T = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    M = ~np.isnan(Y)
    Yz = np.where(M, Y, 0.0)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    Tm = np.broadcast_to(T, Y.shape)
    tbar = (Tm * M).sum(axis=1) / cnt_safe
    ybar = (Yz * M).sum(axis=1) / cnt_safe
    dt = np.where(M, Tm - tbar[:, None], 0.0)
    dy = np.where(M, Yz - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    valid = (cnt >= 2) & (var > 0)
    slope = np.full(Y.shape[0], np.nan)
    slope[valid] = cov[valid] / var[valid]
    return pd.Series(slope, index=s1.index, dtype=float)


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. xg_peak_to_recent_gap
    xg_s1 = _get_numeric(df, "xG per 90_s1")
    xg_s2 = _get_numeric(df, "xG per 90_s2")
    xg_s3 = _get_numeric(df, "xG per 90_s3")
    xg_s4 = _get_numeric(df, "xG per 90_s4")
    xg_s5 = _get_numeric(df, "xG per 90_s5")
    xg_peak = _max_slots(xg_s1, xg_s2, xg_s3, xg_s4, xg_s5)
    out["xg_peak_to_recent_gap"] = xg_peak - xg_s1

    # 2. interception_recent_minus_history
    int_s1 = _get_numeric(df, "Interceptions per 90_s1")
    int_s2 = _get_numeric(df, "Interceptions per 90_s2")
    int_s3 = _get_numeric(df, "Interceptions per 90_s3")
    int_s4 = _get_numeric(df, "Interceptions per 90_s4")
    int_s5 = _get_numeric(df, "Interceptions per 90_s5")
    out["interception_recent_minus_history"] = int_s1 - _mean_older(int_s2, int_s3, int_s4, int_s5)

    # 3. offensive_duel_success_recent_minus_history
    od_s1 = _get_numeric(df, "Offensive duels won, %_s1")
    od_s2 = _get_numeric(df, "Offensive duels won, %_s2")
    od_s3 = _get_numeric(df, "Offensive duels won, %_s3")
    od_s4 = _get_numeric(df, "Offensive duels won, %_s4")
    od_s5 = _get_numeric(df, "Offensive duels won, %_s5")
    out["offensive_duel_success_recent_minus_history"] = od_s1 - _mean_older(od_s2, od_s3, od_s4, od_s5)

    # 4. progressive_runs_recent_to_history_ratio
    pr_s1 = _get_numeric(df, "Progressive runs per 90_s1")
    pr_s2 = _get_numeric(df, "Progressive runs per 90_s2")
    pr_s3 = _get_numeric(df, "Progressive runs per 90_s3")
    pr_s4 = _get_numeric(df, "Progressive runs per 90_s4")
    pr_s5 = _get_numeric(df, "Progressive runs per 90_s5")
    pr_hist = _mean_older(pr_s2, pr_s3, pr_s4, pr_s5)
    pr_hist = pr_hist.where(pr_hist > 0)
    out["progressive_runs_recent_to_history_ratio"] = pr_s1 / pr_hist

    # 5. injury_days_per_1000_minutes_s1
    inj = _get_numeric(df, "inj_days_out_s1")
    minutes = _get_numeric(df, "minutes_s1")
    minutes = minutes.where(minutes > 0)
    out["injury_days_per_1000_minutes_s1"] = inj / minutes * 1000

    # 6. accurate_forward_passes_per90_s1
    fwd = _get_numeric(df, "Forward passes per 90_s1")
    fwd_acc = _get_numeric(df, "Accurate forward passes, %_s1")
    out["accurate_forward_passes_per90_s1"] = fwd * fwd_acc / 100

    # 7. passes_per90_trend_slope
    ps_s1 = _get_numeric(df, "Passes per 90_s1")
    ps_s2 = _get_numeric(df, "Passes per 90_s2")
    ps_s3 = _get_numeric(df, "Passes per 90_s3")
    ps_s4 = _get_numeric(df, "Passes per 90_s4")
    ps_s5 = _get_numeric(df, "Passes per 90_s5")
    out["passes_per90_trend_slope"] = _slope_passes(ps_s1, ps_s2, ps_s3, ps_s4, ps_s5)

    # 8. successful_dribbles_per90_s1
    drb = _get_numeric(df, "Dribbles per 90_s1")
    drb_succ = _get_numeric(df, "Successful dribbles, %_s1")
    out["successful_dribbles_per90_s1"] = drb * drb_succ / 100

    return out