def _has_any_slot(df, base, slots=range(1, 6)):
    return any(f"{base}_s{k}" in df.columns for k in slots)


def _slot_matrix(df, base, slots=range(1, 6)):
    cols = []
    for k in slots:
        name = f"{base}_s{k}"
        if name in df.columns:
            cols.append(pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(len(df), np.nan))
    return np.column_stack(cols)


def _single_col(df, base):
    name = f"{base}_s1"
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _ols_slope_t_neg_k(Y):
    # Y: (n, 5) with columns k=1..5, time index t = -k
    t = -np.arange(1, 6, dtype=float)
    obs = ~np.isnan(Y)
    cnt = obs.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    Yz = np.where(obs, Y, 0.0)
    tbar = np.where(obs, t, 0.0).sum(axis=1) / cnt_safe
    ybar = Yz.sum(axis=1) / cnt_safe
    dt = np.where(obs, t - tbar[:, None], 0.0)
    dy = np.where(obs, Yz - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    valid = (cnt >= 2) & (var > 0)
    out = np.full(Y.shape[0], np.nan)
    out[valid] = cov[valid] / var[valid]
    return out


def _masked_mean(M):
    obs = ~np.isnan(M)
    cnt = obs.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    total = np.where(obs, M, 0.0).sum(axis=1)
    out = np.where(cnt > 0, total / cnt_safe, np.nan)
    return out


def _masked_std_ddof1(M):
    obs = ~np.isnan(M)
    cnt = obs.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    Mz = np.where(obs, M, 0.0)
    mean = Mz.sum(axis=1) / cnt_safe
    dev = np.where(obs, Mz - mean[:, None], 0.0)
    denom = np.where(cnt > 1, cnt - 1, 1)
    var = (dev * dev).sum(axis=1) / denom
    out = np.where(cnt >= 2, np.sqrt(var), np.nan)
    return out


def derive_midfielder_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    # 1. club_tier_move_delta
    if _has_any_slot(df, "club_tier", [1]) or "club_tier_d" in df.columns:
        if "club_tier_d" in df.columns and "club_tier_s1" in df.columns:
            d = pd.to_numeric(df["club_tier_d"], errors="coerce").to_numpy(dtype=float)
            s1 = pd.to_numeric(df["club_tier_s1"], errors="coerce").to_numpy(dtype=float)
            out["club_tier_move_delta"] = s1 - d
        else:
            out["club_tier_move_delta"] = np.nan
    else:
        out["club_tier_move_delta"] = np.nan

    # 2. final_third_accuracy_trend_slope
    if _has_any_slot(df, "Accurate passes to final third, %"):
        Y = _slot_matrix(df, "Accurate passes to final third, %")
        out["final_third_accuracy_trend_slope"] = _ols_slope_t_neg_k(Y)
    else:
        out["final_third_accuracy_trend_slope"] = np.nan

    # 3. xa_per_key_pass_quality_s1
    if "xA per 90_s1" in df.columns and "Key passes per 90_s1" in df.columns:
        xa = pd.to_numeric(df["xA per 90_s1"], errors="coerce").to_numpy(dtype=float)
        kp = pd.to_numeric(df["Key passes per 90_s1"], errors="coerce").to_numpy(dtype=float)
        valid = (~np.isnan(xa)) & (~np.isnan(kp)) & (kp > 0)
        res = np.full(n, np.nan)
        res[valid] = xa[valid] / kp[valid]
        out["xa_per_key_pass_quality_s1"] = res
    else:
        out["xa_per_key_pass_quality_s1"] = np.nan

    # 4. offensive_duel_wins_per90_history_mean
    if _has_any_slot(df, "Offensive duels per 90") and _has_any_slot(df, "Offensive duels won, %"):
        vol = _slot_matrix(df, "Offensive duels per 90")
        win = _slot_matrix(df, "Offensive duels won, %")
        prod = vol * win / 100.0
        out["offensive_duel_wins_per90_history_mean"] = _masked_mean(prod)
    else:
        out["offensive_duel_wins_per90_history_mean"] = np.nan

    # 5. defensive_actions_trend_slope
    if _has_any_slot(df, "Successful defensive actions per 90"):
        Y = _slot_matrix(df, "Successful defensive actions per 90")
        out["defensive_actions_trend_slope"] = _ols_slope_t_neg_k(Y)
    else:
        out["defensive_actions_trend_slope"] = np.nan

    # 6. back_pass_share_s1
    if "Back passes per 90_s1" in df.columns and "Passes per 90_s1" in df.columns:
        bp = pd.to_numeric(df["Back passes per 90_s1"], errors="coerce").to_numpy(dtype=float)
        ps = pd.to_numeric(df["Passes per 90_s1"], errors="coerce").to_numpy(dtype=float)
        valid = (~np.isnan(bp)) & (~np.isnan(ps)) & (ps > 0)
        res = np.full(n, np.nan)
        res[valid] = bp[valid] / ps[valid]
        out["back_pass_share_s1"] = res
    else:
        out["back_pass_share_s1"] = np.nan

    # 7. pass_length_dispersion_observed
    if _has_any_slot(df, "Average pass length, m"):
        M = _slot_matrix(df, "Average pass length, m")
        out["pass_length_dispersion_observed"] = _masked_std_ddof1(M)
    else:
        out["pass_length_dispersion_observed"] = np.nan

    # 8. duel_volume_recent_vs_history
    if _has_any_slot(df, "Duels per 90"):
        s1 = _single_col(df, "Duels per 90")
        older = _slot_matrix(df, "Duels per 90", slots=range(2, 6))
        older_mean = _masked_mean(older)
        res = np.where(~np.isnan(s1) & ~np.isnan(older_mean), s1 - older_mean, np.nan)
        out["duel_volume_recent_vs_history"] = res
    else:
        out["duel_volume_recent_vs_history"] = np.nan

    # 9. accurate_crosses_per90_history_mean
    if _has_any_slot(df, "Crosses per 90") and _has_any_slot(df, "Accurate crosses, %"):
        vol = _slot_matrix(df, "Crosses per 90")
        acc = _slot_matrix(df, "Accurate crosses, %")
        prod = vol * acc / 100.0
        out["accurate_crosses_per90_history_mean"] = _masked_mean(prod)
    else:
        out["accurate_crosses_per90_history_mean"] = np.nan

    return out