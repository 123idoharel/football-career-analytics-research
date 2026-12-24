def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, prefix, n_slots=5):
    data = {}
    for k in range(1, n_slots + 1):
        data[k] = _numeric_column(df, f"{prefix}_s{k}")
    return pd.DataFrame(data, index=df.index, columns=list(range(1, n_slots + 1)))


def _mean_of_slots(slots, ks):
    return slots[ks].mean(axis=1, skipna=True)


def _trend_slope(slots):
    Y = slots.to_numpy(dtype=float)
    M = ~np.isnan(Y)
    Yz = np.where(M, Y, 0.0)
    n_slots = Y.shape[1]
    T = np.broadcast_to(-np.arange(1, n_slots + 1, dtype=float), Y.shape)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    tbar = (T * M).sum(axis=1) / cnt_safe
    ybar = (Yz * M).sum(axis=1) / cnt_safe
    dt = np.where(M, T - tbar[:, None], 0.0)
    dy = np.where(M, Yz - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    valid = (cnt >= 2) & (var > 0)
    slope = np.full(Y.shape[0], np.nan)
    slope[valid] = cov[valid] / var[valid]
    return pd.Series(slope, index=slots.index, dtype=float)


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)
    older = [2, 3, 4, 5]

    # 1. xg_peak_to_recent_gap
    xg = _slot_frame(df, "xG per 90")
    xg_peak = xg.max(axis=1, skipna=True)
    out["xg_peak_to_recent_gap"] = xg_peak - xg[1]

    # 2. interception_recent_minus_history
    intc = _slot_frame(df, "Interceptions per 90")
    out["interception_recent_minus_history"] = intc[1] - _mean_of_slots(intc, older)

    # 3. offensive_duel_success_recent_minus_history
    odw = _slot_frame(df, "Offensive duels won, %")
    out["offensive_duel_success_recent_minus_history"] = odw[1] - _mean_of_slots(odw, older)

    # 4. progressive_runs_recent_to_history_ratio
    prog = _slot_frame(df, "Progressive runs per 90")
    prog_hist = _mean_of_slots(prog, older)
    prog_hist = prog_hist.where(prog_hist > 0)
    out["progressive_runs_recent_to_history_ratio"] = prog[1] / prog_hist

    # 5. injury_days_per_1000_minutes_s1
    inj = _numeric_column(df, "inj_days_out_s1")
    minutes = _numeric_column(df, "minutes_s1")
    minutes = minutes.where(minutes > 0)
    out["injury_days_per_1000_minutes_s1"] = inj / minutes * 1000

    # 6. accurate_forward_passes_per90_s1
    fwd = _numeric_column(df, "Forward passes per 90_s1")
    fwd_acc = _numeric_column(df, "Accurate forward passes, %_s1")
    out["accurate_forward_passes_per90_s1"] = fwd * fwd_acc / 100

    # 7. passes_per90_trend_slope
    passes = _slot_frame(df, "Passes per 90")
    out["passes_per90_trend_slope"] = _trend_slope(passes)

    # 8. successful_dribbles_per90_s1
    drb = _numeric_column(df, "Dribbles per 90_s1")
    drb_succ = _numeric_column(df, "Successful dribbles, %_s1")
    out["successful_dribbles_per90_s1"] = drb * drb_succ / 100

    return out