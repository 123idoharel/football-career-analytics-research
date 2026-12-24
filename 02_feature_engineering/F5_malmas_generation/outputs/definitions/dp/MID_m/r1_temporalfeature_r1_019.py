def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_slots(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    return pd.DataFrame({k: _get_numeric(df, c) for k, c in zip(range(1, n_slots + 1), cols)}, index=df.index)


def _get_slots_named(df, base_name, n_slots=5):
    return pd.DataFrame(
        {k: _get_numeric(df, f"{base_name}_s{k}") for k in range(1, n_slots + 1)},
        index=df.index,
    )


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

    # 1. xg_peak_to_recent_gap
    xg = _get_slots(df, "xG per 90")
    peak = xg.max(axis=1, skipna=True)
    out["xg_peak_to_recent_gap"] = peak - xg[1]

    # 2. interception_recent_minus_history
    int_slots = _get_slots(df, "Interceptions per 90")
    int_hist_mean = int_slots[[2, 3, 4, 5]].mean(axis=1, skipna=True)
    out["interception_recent_minus_history"] = int_slots[1] - int_hist_mean

    # 3. offensive_duel_success_recent_minus_history
    od_slots = _get_slots_named(df, "Offensive duels won, %")
    od_hist_mean = od_slots[[2, 3, 4, 5]].mean(axis=1, skipna=True)
    out["offensive_duel_success_recent_minus_history"] = od_slots[1] - od_hist_mean

    # 4. progressive_runs_recent_to_history_ratio
    pr_slots = _get_slots(df, "Progressive runs per 90")
    pr_hist_mean = pr_slots[[2, 3, 4, 5]].mean(axis=1, skipna=True)
    pr_hist_denom = pr_hist_mean.where(pr_hist_mean > 0)
    out["progressive_runs_recent_to_history_ratio"] = pr_slots[1] / pr_hist_denom

    # 5. injury_days_per_1000_minutes_s1
    inj = _get_numeric(df, "inj_days_out_s1")
    minutes = _get_numeric(df, "minutes_s1").where(lambda x: x > 0)
    out["injury_days_per_1000_minutes_s1"] = inj / minutes * 1000

    # 6. accurate_forward_passes_per90_s1
    fwd = _get_numeric(df, "Forward passes per 90_s1")
    fwd_acc = _get_numeric(df, "Accurate forward passes, %_s1")
    out["accurate_forward_passes_per90_s1"] = fwd * fwd_acc / 100

    # 7. passes_per90_trend_slope
    passes_slots = _get_slots(df, "Passes per 90")
    out["passes_per90_trend_slope"] = _trend_slope(passes_slots)

    # 8. successful_dribbles_per90_s1
    drb = _get_numeric(df, "Dribbles per 90_s1")
    drb_succ = _get_numeric(df, "Successful dribbles, %_s1")
    out["successful_dribbles_per90_s1"] = drb * drb_succ / 100

    return out