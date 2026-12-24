def _slot_values(df, base):
    prefix = base + "_s"
    found = {}
    for col in df.columns:
        s = str(col)
        if s.startswith(prefix) and s[len(prefix):].isdigit():
            found[int(s[len(prefix):])] = col
    keys = sorted(found)
    if not keys:
        return [], None
    values = np.column_stack([
        pd.to_numeric(df[found[k]], errors="coerce").to_numpy(dtype=float)
        for k in keys
    ])
    return keys, values


def _aligned_pair(df, base_a, base_b):
    keys_a, A = _slot_values(df, base_a)
    keys_b, B = _slot_values(df, base_b)
    if A is None or B is None:
        return None, None
    common = [k for k in keys_a if k in keys_b]
    if not common:
        return None, None
    idx_a = [keys_a.index(k) for k in common]
    idx_b = [keys_b.index(k) for k in common]
    return A[:, idx_a], B[:, idx_b]


def _weighted_ratio(df, base_value, base_weight):
    n = len(df)
    V, W = _aligned_pair(df, base_value, base_weight)
    out = np.full(n, np.nan)
    if V is None:
        return pd.Series(out, index=df.index)
    M = ~np.isnan(V) & ~np.isnan(W)
    num = np.where(M, V * W, 0.0).sum(axis=1)
    den = np.where(M, W, 0.0).sum(axis=1)
    seen = M.sum(axis=1)
    valid = (seen > 0) & (den != 0)
    out[valid] = num[valid] / den[valid]
    return pd.Series(out, index=df.index)


def _pooled_ratio(df, base_num, base_den):
    n = len(df)
    N, D = _aligned_pair(df, base_num, base_den)
    out = np.full(n, np.nan)
    if N is None:
        return pd.Series(out, index=df.index)
    M = ~np.isnan(N) & ~np.isnan(D)
    num = np.where(M, N, 0.0).sum(axis=1)
    den = np.where(M, D, 0.0).sum(axis=1)
    seen = M.sum(axis=1)
    valid = (seen > 0) & (den != 0)
    out[valid] = num[valid] / den[valid]
    return pd.Series(out, index=df.index)


def _attacking_share(df, base_att, base_def):
    n = len(df)
    A, Dd = _aligned_pair(df, base_att, base_def)
    out = np.full(n, np.nan)
    if A is None:
        return pd.Series(out, index=df.index)
    M = ~np.isnan(A) & ~np.isnan(Dd)
    att_sum = np.where(M, A, 0.0).sum(axis=1)
    def_sum = np.where(M, Dd, 0.0).sum(axis=1)
    total = att_sum + def_sum
    seen = M.sum(axis=1)
    valid = (seen > 0) & (total != 0)
    out[valid] = att_sum[valid] / total[valid]
    return pd.Series(out, index=df.index)


def _slope_negative_k(df, base):
    n = len(df)
    out = np.full(n, np.nan)
    keys, Y = _slot_values(df, base)
    if Y is None:
        return pd.Series(out, index=df.index)
    T = -np.asarray(keys, dtype=float)
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1).astype(float)
    Y0 = np.where(M, Y, 0.0)
    Tm = np.where(M, T[None, :], 0.0)
    Sy = Y0.sum(axis=1)
    St = Tm.sum(axis=1)
    Sty = (Tm * Y0).sum(axis=1)
    Stt = np.where(M, (T ** 2)[None, :], 0.0).sum(axis=1)
    denom = cnt * Stt - St ** 2
    valid = (cnt >= 2) & (denom != 0)
    out[valid] = (cnt[valid] * Sty[valid] - St[valid] * Sy[valid]) / denom[valid]
    return pd.Series(out, index=df.index)


def _observed_mean(df, base):
    n = len(df)
    out = np.full(n, np.nan)
    _, Y = _slot_values(df, base)
    if Y is None:
        return pd.Series(out, index=df.index)
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1)
    s = np.where(M, Y, 0.0).sum(axis=1)
    valid = cnt > 0
    out[valid] = s[valid] / cnt[valid]
    return pd.Series(out, index=df.index)


def _log1p_direct(df, col):
    n = len(df)
    if col not in df.columns:
        return pd.Series(np.full(n, np.nan), index=df.index)
    x = pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.log1p(x.where(x > -1)), index=df.index)


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    result["log1p_mv_end_eur_s1"] = _log1p_direct(df, "mv_end_eur_s1")

    result["cross_accuracy_volume_weighted_observed"] = _weighted_ratio(
        df, "Accurate crosses, %", "Crosses per 90"
    )

    result["xg_per_shot_pooled_observed"] = _pooled_ratio(
        df, "xG per 90", "Shots per 90"
    )

    result["attacking_share_of_successful_actions_pooled"] = _attacking_share(
        df, "Successful attacking actions per 90", "Successful defensive actions per 90"
    )

    result["duel_win_volume_weighted_observed"] = _weighted_ratio(
        df, "Duels won, %", "Duels per 90"
    )

    result["through_pass_success_volume_weighted_observed"] = _weighted_ratio(
        df, "Accurate through passes, %", "Through passes per 90"
    )

    result["final_third_pass_volume_slope_observed"] = _slope_negative_k(
        df, "Passes to final third per 90"
    )

    result["long_pass_length_observed_mean"] = _observed_mean(
        df, "Average long pass length, m"
    )

    return result