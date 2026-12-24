def _find_slots(df, base):
    prefix = base + "_s"
    found = {}
    for col in df.columns:
        if isinstance(col, str) and col.startswith(prefix):
            suffix = col[len(prefix):]
            if suffix.isdigit():
                found[int(suffix)] = col
    return dict(sorted(found.items()))


def _get_matrix(df, base):
    slots = _find_slots(df, base)
    if not slots:
        return None, None
    ks = list(slots.keys())
    cols = [
        pd.to_numeric(df[slots[k]], errors="coerce").to_numpy(dtype=float)
        for k in ks
    ]
    V = np.column_stack(cols) if cols else np.empty((len(df), 0))
    return ks, V


def _nan_vec(n):
    return np.full(n, np.nan)


def _row_mean(W):
    obs = ~np.isnan(W)
    cnt = obs.sum(axis=1)
    tot = np.where(obs, W, 0.0).sum(axis=1)
    return np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan)


def _row_slope(ks, V):
    T = -np.asarray(ks, dtype=float)
    obs = ~np.isnan(V)
    n = obs.sum(axis=1).astype(float)
    Tm = np.where(obs, T[None, :], 0.0)
    Y = np.where(obs, V, 0.0)
    sx = Tm.sum(axis=1)
    sy = Y.sum(axis=1)
    sxx = (Tm * Tm).sum(axis=1)
    sxy = (Tm * Y).sum(axis=1)
    den = n * sxx - sx * sx
    num = n * sxy - sx * sy
    valid = (n >= 2) & (den != 0)
    safe_den = np.where(valid, den, 1.0)
    return np.where(valid, num / safe_den, np.nan)


def _safe_product_matrix(V1, V2, scale=1.0):
    P = V1 * V2 / scale
    return P


def engineer_features(df):
    n = len(df)
    out = {}

    # 1. prog_pass_volume_peak_share
    ks, V = _get_matrix(df, "Progressive passes per 90")
    if V is None or V.size == 0:
        out["prog_pass_volume_peak_share"] = _nan_vec(n)
    else:
        pooled = V[~np.isnan(V)]
        if pooled.size == 0:
            out["prog_pass_volume_peak_share"] = _nan_vec(n)
        else:
            p75 = np.percentile(pooled, 75)
            obs = ~np.isnan(V)
            ind = np.where(obs, (V > p75).astype(float), 0.0)
            cnt = obs.sum(axis=1)
            share = np.where(cnt >= 1, ind.sum(axis=1) / np.maximum(cnt, 1), np.nan)
            out["prog_pass_volume_peak_share"] = share.astype(float)

    # 2. final_third_accuracy_trend
    ks, V = _get_matrix(df, "Accurate passes to penalty area, %")
    if V is None or V.size == 0:
        out["final_third_accuracy_trend"] = _nan_vec(n)
    else:
        out["final_third_accuracy_trend"] = _row_slope(ks, V)

    # 3. prog_pass_accuracy_observed_mean
    ks, V = _get_matrix(df, "Accurate progressive passes, %")
    if V is None or V.size == 0:
        out["prog_pass_accuracy_observed_mean"] = _nan_vec(n)
    else:
        out["prog_pass_accuracy_observed_mean"] = _row_mean(V)

    # 4. box_pass_successful_volume_observed_mean
    ks_a, A = _get_matrix(df, "Passes to penalty area per 90")
    ks_b, B = _get_matrix(df, "Accurate passes to penalty area, %")
    if A is None or B is None or A.size == 0 or B.size == 0:
        out["box_pass_successful_volume_observed_mean"] = _nan_vec(n)
    else:
        common = [k for k in ks_a if k in ks_b]
        if not common:
            out["box_pass_successful_volume_observed_mean"] = _nan_vec(n)
        else:
            Ai = np.column_stack([A[:, ks_a.index(k)] for k in common])
            Bi = np.column_stack([B[:, ks_b.index(k)] for k in common])
            P = _safe_product_matrix(Ai, Bi, 100.0)
            out["box_pass_successful_volume_observed_mean"] = _row_mean(P)

    # 5. defensive_duel_won_count_observed_mean
    ks_a, A = _get_matrix(df, "Defensive duels per 90")
    ks_b, B = _get_matrix(df, "Defensive duels won, %")
    if A is None or B is None or A.size == 0 or B.size == 0:
        out["defensive_duel_won_count_observed_mean"] = _nan_vec(n)
    else:
        common = [k for k in ks_a if k in ks_b]
        if not common:
            out["defensive_duel_won_count_observed_mean"] = _nan_vec(n)
        else:
            Ai = np.column_stack([A[:, ks_a.index(k)] for k in common])
            Bi = np.column_stack([B[:, ks_b.index(k)] for k in common])
            P = _safe_product_matrix(Ai, Bi, 100.0)
            out["defensive_duel_won_count_observed_mean"] = _row_mean(P)

    # 6. minutes_availability_share
    ks, M = _get_matrix(df, "minutes")
    if M is None or M.size == 0:
        out["minutes_availability_share"] = _nan_vec(n)
    else:
        obs = ~np.isnan(M)
        cnt = obs.sum(axis=1)
        ind = np.where(obs, (M >= 1500).astype(float), 0.0)
        share = np.where(cnt > 0, ind.sum(axis=1) / np.maximum(cnt, 1), np.nan)
        out["minutes_availability_share"] = share.astype(float)

    # 7. injury_days_per_1000_minutes_observed_mean
    ks_i, I = _get_matrix(df, "inj_days_out")
    ks_m, Mn = _get_matrix(df, "minutes")
    if I is None or Mn is None or I.size == 0 or Mn.size == 0:
        out["injury_days_per_1000_minutes_observed_mean"] = _nan_vec(n)
    else:
        common = [k for k in ks_i if k in ks_m]
        if not common:
            out["injury_days_per_1000_minutes_observed_mean"] = _nan_vec(n)
        else:
            Ii = np.column_stack([I[:, ks_i.index(k)] for k in common])
            Mi = np.column_stack([Mn[:, ks_m.index(k)] for k in common])
            valid = (~np.isnan(Ii)) & (~np.isnan(Mi)) & (Mi > 0)
            safe_m = np.where(valid, Mi, 1.0)
            R = np.where(valid, Ii / safe_m * 1000.0, np.nan)
            out["injury_days_per_1000_minutes_observed_mean"] = _row_mean(R)

    # 8. club_tier_step_observed
    ks, T = _get_matrix(df, "club_tier")
    if T is None or T.size == 0 or 1 not in ks:
        out["club_tier_step_observed"] = _nan_vec(n)
    else:
        obs = ~np.isnan(T)
        cnt = obs.sum(axis=1)
        oldest = _nan_vec(n)
        for j in range(T.shape[1]):
            oldest = np.where(obs[:, j], T[:, j], oldest)
        s1 = T[:, ks.index(1)]
        step = oldest - s1
        out["club_tier_step_observed"] = np.where(cnt >= 2, step, np.nan)

    return pd.DataFrame(out, index=df.index)