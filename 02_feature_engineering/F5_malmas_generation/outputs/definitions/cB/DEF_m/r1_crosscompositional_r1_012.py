def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _mat(df, prefix, slots):
    cols = [_col(df, prefix + str(k)) for k in slots]
    return np.column_stack(cols) if cols else np.empty((len(df), 0))


def _slope_neg_recency(Y, W, slots):
    n = Y.shape[0]
    out = np.full(n, np.nan, dtype=float)
    x_all = -np.asarray(slots, dtype=float)
    for i in range(n):
        m = ~np.isnan(Y[i]) & ~np.isnan(W[i])
        if m.sum() < 2:
            continue
        xs, ys = x_all[m], Y[i][m]
        xc = xs - xs.mean()
        den = (xc ** 2).sum()
        if den <= 0:
            continue
        out[i] = (xc * (ys - ys.mean())).sum() / den
    return out


def _cv_interceptions(P):
    n = P.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        v = P[i][~np.isnan(P[i])]
        if v.size < 2:
            continue
        m = v.mean()
        if m > 0:
            out[i] = v.std(ddof=1) / m
    return out


def _aerial_product(a, b):
    out = np.full(a.shape[0], np.nan, dtype=float)
    m = ~np.isnan(a) & ~np.isnan(b)
    out[m] = a[m] * b[m] / 100.0
    return out


def _minutes_per_match(M, A):
    n = M.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        m = ~np.isnan(M[i]) & ~np.isnan(A[i])
        if m.sum() < 1:
            continue
        sa = A[i][m].sum()
        if sa == 0:
            continue
        out[i] = M[i][m].sum() / sa
    return out


def _availability(mins, inj):
    out = np.full(mins.shape[0], np.nan, dtype=float)
    m = ~np.isnan(mins) & ~np.isnan(inj)
    d = mins + inj
    v = m & (d != 0)
    out[v] = mins[v] / d[v]
    return out


def _tier_trajectory(T):
    n = T.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        obs = np.where(~np.isnan(T[i]))[0]
        if obs.size < 2 or np.isnan(T[i][0]):
            continue
        out[i] = T[i][obs.max()] - T[i][0]
    return out


def build_derived_features(df):
    slots = [1, 2, 3, 4, 5]
    idx = df.index
    n = len(df)

    duel_pp90 = _mat(df, "Defensive duels per 90_s", slots)
    duel_won = _mat(df, "Defensive duels won, %_s", slots)
    padj_int = _mat(df, "PAdj Interceptions_s", slots)
    minutes = _mat(df, "minutes_s", slots)
    matches = _mat(df, "matches_s", slots)
    tiers = _mat(df, "tier_s", slots)

    cols = {}
    cols["defensive_duel" + "_volume_trend"] = _slope_neg_recency(duel_pp90, duel_won, slots) if n else np.empty(0)
    cols["interception" + "_consistency_cv"] = _cv_interceptions(padj_int) if n else np.empty(0)
    cols["aerial" + "_wins_p90_s1"] = _aerial_product(
        _col(df, "Aerial duels per 90_s1"), _col(df, "Aerial duels won, %_s1")
    )
    cols["workload" + "_minutes_per_match"] = _minutes_per_match(minutes, matches)
    cols["availability" + "_ratio_s1"] = _availability(
        _col(df, "minutes_s1"), _col(df, "inj_days_out_s1")
    )
    cols["league" + "_tier_trajectory"] = _tier_trajectory(tiers)

    return pd.DataFrame(cols, index=idx)