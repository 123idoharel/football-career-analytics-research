def _get_series(df, name, available):
    if name in available:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _stack(df, names, available):
    return np.column_stack([_get_series(df, c, available) for c in names])


def _div(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    out = np.full(np.broadcast(num, den).shape, np.nan)
    mask = (den != 0) & ~np.isnan(den) & ~np.isnan(num)
    np.divide(num, den, out=out, where=mask)
    return out


def _masked_mean(Y):
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1).astype(float)
    total = np.where(M, Y, 0.0).sum(axis=1)
    return _div(total, cnt)


def derive_features(df):
    available = set(df.columns)
    out = {}

    # 1. accurate_box_entries_per90_history_mean
    P = _stack(df, [f"Passes to penalty area per 90_s{k}" for k in range(1, 6)], available)
    A = _stack(df, [f"Accurate passes to penalty area, %_s{k}" for k in range(1, 6)], available)
    out["accurate_box_entries_per90_history_mean"] = _masked_mean(P * A / 100.0)

    # 2. pass_length_style_shift_s1
    S = _stack(df, [f"Average pass length, m_s{k}" for k in range(1, 6)], available)
    s1 = S[:, 0]
    older = S[:, 1:]
    older_cnt = (~np.isnan(older)).sum(axis=1)
    older_mean = _masked_mean(older)
    valid = ~np.isnan(s1) & (older_cnt >= 1)
    out["pass_length_style_shift_s1"] = np.where(valid, s1 - older_mean, np.nan)

    # 3. defensive_duel_success_slope
    D = _stack(df, [f"Defensive duels won, %_s{k}" for k in range(1, 6)], available)
    M = ~np.isnan(D)
    cnt = M.sum(axis=1)
    t = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    tbar = _div((M * t).sum(axis=1), cnt)
    ybar = _div(np.where(M, D, 0.0).sum(axis=1), cnt)
    dt = np.where(M, t[None, :] - tbar[:, None], 0.0)
    dy = np.where(M, D - ybar[:, None], 0.0)
    slope = _div((dt * dy).sum(axis=1), (dt * dt).sum(axis=1))
    out["defensive_duel_success_slope"] = np.where(cnt >= 2, slope, np.nan)

    # 4. key_passes_recent_vs_history_delta
    K = _stack(df, [f"Key passes per 90_s{k}" for k in range(1, 6)], available)
    k1 = K[:, 0]
    k_cnt = (~np.isnan(K)).sum(axis=1)
    k_mean = _masked_mean(K)
    valid = ~np.isnan(k1) & (k_cnt >= 2)
    out["key_passes_recent_vs_history_delta"] = np.where(valid, k1 - k_mean, np.nan)

    # 5. aerial_duels_won_per90_history_mean
    AD = _stack(df, [f"Aerial duels per 90_s{k}" for k in range(1, 6)], available)
    AW = _stack(df, [f"Aerial duels won, %_s{k}" for k in range(1, 6)], available)
    out["aerial_duels_won_per90_history_mean"] = _masked_mean(AD * AW / 100.0)

    # 6. minutes_per_injury_spell_s1
    minutes_s1 = _get_series(df, "minutes_s1", available)
    inj_s1 = _get_series(df, "inj_count_s1", available)
    out["minutes_per_injury_spell_s1"] = _div(minutes_s1, inj_s1 + 1.0)

    # 7. smart_passes_self_zscore_s1
    SP = _stack(df, [f"Smart passes per 90_s{k}" for k in range(1, 6)], available)
    sp1 = SP[:, 0]
    sp_obs = ~np.isnan(SP)
    sp_cnt = sp_obs.sum(axis=1)
    sp_mean = _masked_mean(SP)
    sp_dev = np.where(sp_obs, SP - sp_mean[:, None], 0.0)
    sp_var = _div((sp_dev ** 2).sum(axis=1), sp_cnt - 1.0)
    sp_std = np.sqrt(sp_var)
    z = _div(sp1 - sp_mean, sp_std)
    valid = ~np.isnan(sp1) & (sp_cnt >= 2) & (sp_std > 0)
    out["smart_passes_self_zscore_s1"] = np.where(valid, z, np.nan)

    # 8. interceptions_per90_history_mean
    I = _stack(df, [f"Interceptions per 90_s{k}" for k in range(1, 6)], available)
    out["interceptions_per90_history_mean"] = _masked_mean(I)

    return pd.DataFrame(
        {name: np.asarray(values, dtype=float) for name, values in out.items()},
        index=df.index,
    )