def _col_values(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _slot_matrix(df, base):
    return np.column_stack([_col_values(df, f"{base}_s{k}") for k in range(1, 6)])


def _base_present(df, base):
    return any(f"{base}_s{k}" in df.columns for k in range(1, 6))


def _slope_over_slots(Y):
    n = Y.shape[0]
    out = np.full(n, np.nan, dtype=float)
    obs = ~np.isnan(Y)
    x = np.arange(1, Y.shape[1] + 1, dtype=float)
    xb = np.broadcast_to(x, Y.shape)
    cnt = obs.sum(axis=1).astype(float)
    xs = np.where(obs, xb, 0.0)
    ys = np.where(obs, Y, 0.0)
    sx = xs.sum(axis=1)
    sy = ys.sum(axis=1)
    sxy = (xs * ys).sum(axis=1)
    sxx = (xs * xs).sum(axis=1)
    num = cnt * sxy - sx * sy
    den = cnt * sxx - sx * sx
    valid = (cnt >= 2) & (den > 0)
    out[valid] = num[valid] / den[valid]
    return out


def derive_features(df):
    n = len(df)
    result = {}

    # 1. Mean of final-third entries per 90 (volume x accuracy) over observed slots
    if _base_present(df, "Passes to final third per 90") and _base_present(
        df, "Accurate passes to final third, %"
    ):
        P = _slot_matrix(df, "Passes to final third per 90")
        A = _slot_matrix(df, "Accurate passes to final third, %")
        E = P * A / 100.0
        obs = ~np.isnan(E)
        cnt = obs.sum(axis=1)
        s = np.where(obs, E, 0.0).sum(axis=1)
        mean = np.full(n, np.nan, dtype=float)
        valid = cnt >= 1
        mean[valid] = s[valid] / cnt[valid]
        result["def_final_third_entries_per90_mean"] = mean

        # 2. Slope of final-third entries over slot index
        result["def_final_third_entries_per90_slope"] = _slope_over_slots(E)
    else:
        result["def_final_third_entries_per90_mean"] = np.full(n, np.nan)
        result["def_final_third_entries_per90_slope"] = np.full(n, np.nan)

    # 3. Volume-weighted defensive duel win rate
    if _base_present(df, "Defensive duels won, %") and _base_present(
        df, "Defensive duels per 90"
    ):
        W = _slot_matrix(df, "Defensive duels won, %")
        D = _slot_matrix(df, "Defensive duels per 90")
        won = W / 100.0 * D
        obs = ~np.isnan(won)
        num = np.where(obs, won, 0.0).sum(axis=1)
        den = np.where(obs, D, 0.0).sum(axis=1)
        out = np.full(n, np.nan, dtype=float)
        valid = (obs.sum(axis=1) >= 1) & (den > 0)
        out[valid] = num[valid] / den[valid]
        result["def_duel_win_volume_weighted"] = out
    else:
        result["def_duel_win_volume_weighted"] = np.full(n, np.nan)

    # 4. Coefficient of variation of successful defensive actions per 90
    if _base_present(df, "Successful defensive actions per 90"):
        X = _slot_matrix(df, "Successful defensive actions per 90")
        obs = ~np.isnan(X)
        cnt = obs.sum(axis=1).astype(float)
        valid = cnt >= 2
        s = np.where(obs, X, 0.0).sum(axis=1)
        mean = np.zeros(n, dtype=float)
        mean[valid] = s[valid] / cnt[valid]
        dev2 = np.where(obs, (X - mean[:, None]) ** 2, 0.0).sum(axis=1)
        std = np.zeros(n, dtype=float)
        std[valid] = np.sqrt(dev2[valid] / cnt[valid])
        out = np.full(n, np.nan, dtype=float)
        ok = valid & (mean != 0)
        out[ok] = std[ok] / mean[ok]
        result["def_actions_consistency_cv"] = out
    else:
        result["def_actions_consistency_cv"] = np.full(n, np.nan)

    # 5. Minutes per match, pooled across observed seasons
    if _base_present(df, "minutes") and _base_present(df, "matches"):
        M = _slot_matrix(df, "minutes")
        Mt = _slot_matrix(df, "matches")
        both = ~np.isnan(M) & ~np.isnan(Mt)
        sum_min = np.where(both, M, 0.0).sum(axis=1)
        sum_mat = np.where(both, Mt, 0.0).sum(axis=1)
        out = np.full(n, np.nan, dtype=float)
        valid = sum_mat > 0
        out[valid] = sum_min[valid] / sum_mat[valid]
        result["workload_minutes_per_match"] = out
    else:
        result["workload_minutes_per_match"] = np.full(n, np.nan)

    # 6. Injury days per 1000 minutes
    if _base_present(df, "inj_days_out") and _base_present(df, "minutes"):
        I = _slot_matrix(df, "inj_days_out")
        M = _slot_matrix(df, "minutes")
        both = ~np.isnan(I) & ~np.isnan(M)
        sum_inj = np.where(both, I, 0.0).sum(axis=1)
        sum_min = np.where(both, M, 0.0).sum(axis=1)
        out = np.full(n, np.nan, dtype=float)
        valid = sum_min > 0
        out[valid] = 1000.0 * sum_inj[valid] / sum_min[valid]
        result["injury_days_per_1000_minutes"] = out
    else:
        result["injury_days_per_1000_minutes"] = np.full(n, np.nan)

    # 7. Trend in progressive pass accuracy
    if _base_present(df, "Accurate progressive passes, %") and _base_present(
        df, "Progressive passes per 90"
    ):
        Y = _slot_matrix(df, "Accurate progressive passes, %")
        Pp = _slot_matrix(df, "Progressive passes per 90")
        Y_masked = np.where(~np.isnan(Pp), Y, np.nan)
        result["progressive_pass_success_slope"] = _slope_over_slots(Y_masked)
    else:
        result["progressive_pass_success_slope"] = np.full(n, np.nan)

    # 8. Change in club tier between latest two seasons
    if _base_present(df, "club_tier"):
        t1 = _col_values(df, "club_tier_s1")
        t2 = _col_values(df, "club_tier_s2")
        result["club_tier_step_latest"] = t2 - t1
    else:
        result["club_tier_step_latest"] = np.full(n, np.nan)

    # 9. Log growth in market value between latest two season starts
    if _base_present(df, "mv_start_eur"):
        v1 = _col_values(df, "mv_start_eur_s1")
        v2 = _col_values(df, "mv_start_eur_s2")
        ok = (~np.isnan(v1)) & (~np.isnan(v2)) & (v1 > 0) & (v2 > 0)
        out = np.full(n, np.nan, dtype=float)
        ratio = np.zeros(n, dtype=float)
        ratio[ok] = v1[ok] / v2[ok]
        out[ok] = np.log(ratio[ok])
        result["market_value_log_growth_latest"] = out
    else:
        result["market_value_log_growth_latest"] = np.full(n, np.nan)

    # 10. Volume-weighted dribble success
    if _base_present(df, "Dribbles per 90") and _base_present(
        df, "Successful dribbles, %"
    ):
        S = _slot_matrix(df, "Successful dribbles, %")
        D = _slot_matrix(df, "Dribbles per 90")
        both = ~np.isnan(S) & ~np.isnan(D)
        num = np.where(both, S / 100.0 * D, 0.0).sum(axis=1)
        den = np.where(both, D, 0.0).sum(axis=1)
        out = np.full(n, np.nan, dtype=float)
        valid = den > 0
        out[valid] = 100.0 * num[valid] / den[valid]
        result["dribble_success_volume_weighted"] = out
    else:
        result["dribble_success_volume_weighted"] = np.full(n, np.nan)

    out_df = pd.DataFrame(result, index=df.index)
    return out_df