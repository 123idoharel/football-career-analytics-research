_SLOT_SUFFIX = "_s"


def _slot_indices(df, bases):
    ks = set()
    for base in bases:
        prefix = base + _SLOT_SUFFIX
        for col in df.columns:
            if isinstance(col, str) and col.startswith(prefix):
                tail = col[len(prefix):]
                if tail.isdigit():
                    ks.add(int(tail))
    return sorted(ks)


def _bases_present(df, bases):
    for base in bases:
        prefix = base + _SLOT_SUFFIX
        found = False
        for col in df.columns:
            if isinstance(col, str) and col.startswith(prefix) and col[len(prefix):].isdigit():
                found = True
                break
        if not found:
            return False
    return True


def _matrix(df, base, ks):
    n = len(df)
    out = np.full((n, len(ks)), np.nan, dtype=float)
    for j, k in enumerate(ks):
        col = f"{base}{_SLOT_SUFFIX}{k}"
        if col in df.columns:
            out[:, j] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _masked_mean(values, mask):
    cnt = mask.sum(axis=1).astype(float)
    total = np.where(mask, values, 0.0).sum(axis=1)
    result = np.full(values.shape[0], np.nan, dtype=float)
    np.divide(total, cnt, out=result, where=cnt > 0)
    return result


def _slot_series(df, base, k):
    col = f"{base}{_SLOT_SUFFIX}{k}"
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _feat_def_duel_win_elite_seasons_count(df):
    base = "Defensive duels won, %"
    ks = _slot_indices(df, [base])
    M = _matrix(df, base, ks)
    obs = ~np.isnan(M)
    Mz = np.where(obs, M, 0.0)
    count = ((Mz >= 70) & obs).sum(axis=1).astype(float)
    result = np.where(obs.any(axis=1), count, np.nan)
    return result


def _feat_aerial_duel_win_recent_minus_mean(df):
    base = "Aerial duels won, %"
    ks = _slot_indices(df, [base])
    M = _matrix(df, base, ks)
    n = len(df)
    obs = ~np.isnan(M)
    has = obs.any(axis=1)
    if M.shape[1] == 0:
        return np.full(n, np.nan)
    idx = np.argmax(obs, axis=1)
    v_recent = M[np.arange(n), idx]
    mean = _masked_mean(M, obs)
    result = np.full(n, np.nan, dtype=float)
    valid = has & ~np.isnan(v_recent) & ~np.isnan(mean)
    result[valid] = v_recent[valid] - mean[valid]
    return result


def _feat_tier_adjusted_def_duel_output_mean(df):
    b_act = "Successful defensive actions per 90"
    b_win = "Defensive duels won, %"
    b_tier = "tier"
    ks = _slot_indices(df, [b_act, b_win, b_tier])
    A = _matrix(df, b_act, ks)
    B = _matrix(df, b_win, ks)
    T = _matrix(df, b_tier, ks)
    valid = ~np.isnan(A) & ~np.isnan(B) & ~np.isnan(T)
    Az = np.where(valid, A, 0.0)
    Bz = np.where(valid, B, 0.0)
    Tz = np.where(valid, T, 0.0)
    contrib = np.where(valid, Az * Bz / 100.0 * (9.0 - Tz) / 8.0, 0.0)
    return _masked_mean(contrib, valid)


def _feat_def_duel_win_instability_cv(df):
    base = "Defensive duels won, %"
    ks = _slot_indices(df, [base])
    M = _matrix(df, base, ks)
    obs = ~np.isnan(M)
    Mz = np.where(obs, M, 0.0)
    cnt = obs.sum(axis=1).astype(float)
    mean = _masked_mean(M, obs)
    mean_safe = np.where(cnt > 0, mean, 0.0)
    dev = np.where(obs, Mz - mean_safe[:, None], 0.0)
    var = np.divide((dev ** 2).sum(axis=1), cnt, out=np.zeros(len(df)), where=cnt > 0)
    std = np.sqrt(var)
    cond = (cnt >= 2) & (mean_safe != 0)
    result = np.full(len(df), np.nan, dtype=float)
    np.divide(std, mean_safe, out=result, where=cond)
    return result


def _feat_def_minus_off_duel_win_s1(df):
    d = _slot_series(df, "Defensive duels won, %", 1)
    o = _slot_series(df, "Offensive duels won, %", 1)
    return d - o


def _feat_competitive_standing_mean_observed(df):
    b_club = "club_tier"
    b_tier = "tier"
    ks = _slot_indices(df, [b_club, b_tier])
    C = _matrix(df, b_club, ks)
    T = _matrix(df, b_tier, ks)
    valid = ~np.isnan(C) & ~np.isnan(T)
    Cz = np.where(valid, C, 1.0)
    Tz = np.where(valid, T, 1.0)
    contrib = np.where(valid, 0.5 * (Cz - 1.0) / 3.0 + 0.5 * (Tz - 1.0) / 7.0, 0.0)
    return _masked_mean(contrib, valid)


def _feat_availability_loss_share_mean_observed(df):
    b_min = "minutes"
    b_inj = "inj_days_out"
    ks = _slot_indices(df, [b_min, b_inj])
    L = _matrix(df, b_min, ks)
    I = _matrix(df, b_inj, ks)
    n = len(df)
    if len(ks) == 0:
        return np.full(n, np.nan)
    both = ~np.isnan(L) & ~np.isnan(I)
    Lz = np.where(both, L, 0.0)
    Iz = np.where(both, I, 0.0)
    denom = Lz + Iz
    valid = both & (denom != 0)
    ratio = np.full(L.shape, np.nan, dtype=float)
    np.divide(Iz, denom, out=ratio, where=valid)
    Rz = np.where(valid, ratio, 0.0)
    return _masked_mean(Rz, valid)


def _feat_aerial_duel_win_slope_per_volume(df):
    b_vol = "Aerial duels per 90"
    b_win = "Aerial duels won, %"
    ks = _slot_indices(df, [b_vol, b_win])
    n = len(df)
    if len(ks) == 0:
        return np.full(n, np.nan)
    V_raw = _matrix(df, b_vol, ks)
    W_raw = _matrix(df, b_win, ks)
    inf_any = (np.isinf(V_raw) | np.isinf(W_raw)).any(axis=1)
    valid = ~np.isnan(V_raw) & ~np.isnan(W_raw) & np.isfinite(V_raw) & np.isfinite(W_raw)
    V = np.where(valid, V_raw, 0.0)
    W = np.where(valid, W_raw, 0.0)
    Y = np.where(valid, W / 100.0 * V, 0.0)
    X = np.broadcast_to(-np.array(ks, dtype=float)[None, :], V.shape)
    X = np.where(valid, X, 0.0)

    cnt = valid.sum(axis=1).astype(float)
    Sx = X.sum(axis=1)
    Sy = Y.sum(axis=1)
    Sxy = (X * Y).sum(axis=1)
    Sxx = (X * X).sum(axis=1)
    num = cnt * Sxy - Sx * Sy
    den = cnt * Sxx - Sx ** 2

    result = np.full(n, np.nan, dtype=float)
    cond = (cnt >= 2) & (den != 0)
    np.divide(num, den, out=result, where=cond)
    result = np.where(inf_any | ~np.isfinite(result), np.nan, result)
    return result


def derive_features(df):
    specs = [
        ("def_duel_win_elite_seasons_count", ["Defensive duels won, %"],
         _feat_def_duel_win_elite_seasons_count),
        ("aerial_duel_win_recent_minus_mean", ["Aerial duels won, %"],
         _feat_aerial_duel_win_recent_minus_mean),
        ("tier_adjusted_def_duel_output_mean",
         ["Successful defensive actions per 90", "Defensive duels won, %", "tier"],
         _feat_tier_adjusted_def_duel_output_mean),
        ("def_duel_win_instability_cv", ["Defensive duels won, %", "Defensive duels per 90"],
         _feat_def_duel_win_instability_cv),
        ("def_minus_off_duel_win_s1", ["Offensive duels won, %", "Defensive duels won, %"],
         _feat_def_minus_off_duel_win_s1),
        ("competitive_standing_mean_observed", ["club_tier", "tier"],
         _feat_competitive_standing_mean_observed),
        ("availability_loss_share_mean_observed", ["minutes", "inj_days_out"],
         _feat_availability_loss_share_mean_observed),
        ("aerial_duel_win_slope_per_volume", ["Aerial duels per 90", "Aerial duels won, %"],
         _feat_aerial_duel_win_slope_per_volume),
    ]

    out = {}
    for name, bases, func in specs:
        if _bases_present(df, bases):
            values = func(df)
        else:
            values = np.full(len(df), np.nan, dtype=float)
        out[name] = np.asarray(values, dtype=float)

    return pd.DataFrame(out, index=df.index)