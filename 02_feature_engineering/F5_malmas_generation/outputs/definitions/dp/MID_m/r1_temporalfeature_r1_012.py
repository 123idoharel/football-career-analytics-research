def _column(df, name):
    n = len(df)
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(n, np.nan)


def _slot_matrix(df, stem):
    cols = [_column(df, f"{stem}_s{k}") for k in range(1, 6)]
    return np.column_stack(cols)


def _safe_div(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    shape = np.broadcast(num, den).shape
    out = np.full(shape, np.nan)
    mask = (den != 0) & ~np.isnan(den) & ~np.isnan(num)
    np.divide(num, den, out=out, where=mask)
    return out


def _masked_mean(Y):
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1).astype(float)
    total = np.where(M, Y, 0.0).sum(axis=1)
    return _safe_div(total, cnt)


def derive_features(df):
    n = len(df)
    out = {}

    # 1. accurate_box_entries_per90_history_mean
    P = _slot_matrix(df, "Passes to penalty area per 90")
    A = _slot_matrix(df, "Accurate passes to penalty area, %")
    completed_box = P * A / 100.0
    out["accurate_box_entries_per90_history_mean"] = _masked_mean(completed_box)

    # 2. pass_length_style_shift_s1
    S = _slot_matrix(df, "Average pass length, m")
    s1_len = S[:, 0]
    older = S[:, 1:]
    older_cnt = (~np.isnan(older)).sum(axis=1)
    older_mean = _masked_mean(older)
    valid = ~np.isnan(s1_len) & (older_cnt >= 1)
    out["pass_length_style_shift_s1"] = np.where(valid, s1_len - older_mean, np.nan)

    # 3. defensive_duel_success_slope
    # t_k = -k, so t increases toward the most recent season (s1). A positive
    # slope therefore already means improving toward the cutoff; no extra
    # negation is applied.
    D = _slot_matrix(df, "Defensive duels won, %")
    M = ~np.isnan(D)
    cnt = M.sum(axis=1)
    t = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    tbar = _safe_div((M * t).sum(axis=1), cnt)
    ybar = _safe_div(np.where(M, D, 0.0).sum(axis=1), cnt)
    dt = np.where(M, t[None, :] - tbar[:, None], 0.0)
    dy = np.where(M, D - ybar[:, None], 0.0)
    num = (dt * dy).sum(axis=1)
    den = (dt * dt).sum(axis=1)
    slope = _safe_div(num, den)
    out["defensive_duel_success_slope"] = np.where(cnt >= 2, slope, np.nan)

    # 4. key_passes_recent_vs_history_delta
    K = _slot_matrix(df, "Key passes per 90")
    k1 = K[:, 0]
    k_cnt = (~np.isnan(K)).sum(axis=1)
    k_mean = _masked_mean(K)
    valid = ~np.isnan(k1) & (k_cnt >= 2)
    out["key_passes_recent_vs_history_delta"] = np.where(valid, k1 - k_mean, np.nan)

    # 5. aerial_duels_won_per90_history_mean
    AD = _slot_matrix(df, "Aerial duels per 90")
    AW = _slot_matrix(df, "Aerial duels won, %")
    won_per90 = AD * AW / 100.0
    out["aerial_duels_won_per90_history_mean"] = _masked_mean(won_per90)

    # 6. minutes_per_injury_spell_s1
    minutes_s1 = _column(df, "minutes_s1")
    inj_s1 = _column(df, "inj_count_s1")
    out["minutes_per_injury_spell_s1"] = _safe_div(minutes_s1, inj_s1 + 1.0)

    # 7. smart_passes_self_zscore_s1
    SP = _slot_matrix(df, "Smart passes per 90")
    sp1 = SP[:, 0]
    sp_cnt = (~np.isnan(SP)).sum(axis=1)
    sp_mean = _masked_mean(SP)
    sp_dev = np.where(~np.isnan(SP), SP - sp_mean[:, None], 0.0)
    sp_var = _safe_div((sp_dev ** 2).sum(axis=1), sp_cnt - 1.0)
    sp_std = np.sqrt(sp_var)
    z = _safe_div(sp1 - sp_mean, sp_std)
    valid = ~np.isnan(sp1) & (sp_cnt >= 2)
    out["smart_passes_self_zscore_s1"] = np.where(valid, z, np.nan)

    # 8. interceptions_per90_history_mean
    I = _slot_matrix(df, "Interceptions per 90")
    out["interceptions_per90_history_mean"] = _masked_mean(I)

    result = pd.DataFrame(
        {name: np.asarray(values, dtype=float) for name, values in out.items()},
        index=df.index,
    )
    return result