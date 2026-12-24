def _numeric_matrix(df, prefix, slots):
    n = len(df)
    mat = np.full((n, len(slots)), np.nan, dtype=float)
    for j, k in enumerate(slots):
        col = f"{prefix}{k}"
        if col in df.columns:
            mat[:, j] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return mat


def _numeric_series(df, col, n):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(n, np.nan, dtype=float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _duel_volume_trend(df, slots):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    required = [f"Defensive duels per 90_s{k}" for k in slots] + \
               [f"Defensive duels won, %_s{k}" for k in slots]
    if not _has_cols(df, required):
        pass
    Y = _numeric_matrix(df, "Defensive duels per 90_s", slots)
    W = _numeric_matrix(df, "Defensive duels won, %_s", slots)
    X_all = -np.array(slots, dtype=float)
    for i in range(n):
        mask = ~np.isnan(Y[i]) & ~np.isnan(W[i])
        if mask.sum() < 2:
            continue
        xs = X_all[mask]
        ys = Y[i][mask]
        xm = xs.mean()
        ym = ys.mean()
        denom = ((xs - xm) ** 2).sum()
        if denom <= 0:
            continue
        out[i] = ((xs - xm) * (ys - ym)).sum() / denom
    return out


def _interception_cv(df, slots):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    P = _numeric_matrix(df, "PAdj Interceptions_s", slots)
    for i in range(n):
        vals = P[i][~np.isnan(P[i])]
        if vals.size < 2:
            continue
        m = vals.mean()
        if m > 0:
            sd = vals.std(ddof=1)
            out[i] = sd / m
    return out


def _aerial_wins_p90_s1(df):
    n = len(df)
    a = _numeric_series(df, "Aerial duels per 90_s1", n)
    b = _numeric_series(df, "Aerial duels won, %_s1", n)
    out = np.full(n, np.nan, dtype=float)
    mask = ~np.isnan(a) & ~np.isnan(b)
    out[mask] = a[mask] * b[mask] / 100.0
    return out


def _workload_minutes_per_match(df, slots):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    M = _numeric_matrix(df, "minutes_s", slots)
    A = _numeric_matrix(df, "matches_s", slots)
    for i in range(n):
        mask = ~np.isnan(M[i]) & ~np.isnan(A[i])
        if mask.sum() < 1:
            continue
        sum_m = M[i][mask].sum()
        sum_a = A[i][mask].sum()
        if sum_a == 0:
            continue
        out[i] = sum_m / sum_a
    return out


def _availability_ratio_s1(df):
    n = len(df)
    mins = _numeric_series(df, "minutes_s1", n)
    inj = _numeric_series(df, "inj_days_out_s1", n)
    out = np.full(n, np.nan, dtype=float)
    mask = ~np.isnan(mins) & ~np.isnan(inj)
    denom = mins + inj
    valid = mask & (denom != 0)
    out[valid] = mins[valid] / denom[valid]
    return out


def _league_tier_trajectory(df, slots):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    T = _numeric_matrix(df, "tier_s", slots)
    for i in range(n):
        observed = np.where(~np.isnan(T[i]))[0]
        if observed.size < 2:
            continue
        s_old_idx = observed.max()
        s1_idx = 0 if slots[0] == 1 else int(np.where(np.array(slots) == 1)[0][0])
        if np.isnan(T[i][s1_idx]):
            continue
        out[i] = T[i][s_old_idx] - T[i][s1_idx]
    return out


def build_derived_features(df):
    slots5 = [1, 2, 3, 4, 5]
    result = pd.DataFrame(index=df.index)
    result["defensive_duel_volume_trend"] = _duel_volume_trend(df, slots5)
    result["interception_consistency_cv"] = _interception_cv(df, slots5)
    result["aerial_wins_p90_s1"] = _aerial_wins_p90_s1(df)
    result["workload_minutes_per_match"] = _workload_minutes_per_match(df, slots5)
    result["availability_ratio_s1"] = _availability_ratio_s1(df)
    result["league_tier_trajectory"] = _league_tier_trajectory(df, slots5)
    return result