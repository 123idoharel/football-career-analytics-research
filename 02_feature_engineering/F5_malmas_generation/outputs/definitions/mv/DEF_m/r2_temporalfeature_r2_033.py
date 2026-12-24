SLOT_IDS = [1, 2, 3, 4, 5]


def _slot_matrix(df, stem):
    n = len(df)
    out = np.full((n, len(SLOT_IDS)), np.nan, dtype=float)
    for j, k in enumerate(SLOT_IDS):
        name = f"{stem}_s{k}"
        if name in df.columns:
            out[:, j] = pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return out


def _mv_growth_per_age_year(df):
    n = len(df)
    mv = _slot_matrix(df, "mv_season_end_eur")
    age = _slot_matrix(df, "age")
    out = np.full(n, np.nan, dtype=float)

    for i in range(n):
        new_ok = (mv[i, 0] > 0) and not np.isnan(age[i, 0])
        if not new_ok:
            continue
        valid_old = [
            j for j in range(len(SLOT_IDS))
            if (mv[i, j] > 0) and not np.isnan(age[i, j])
        ]
        if not valid_old:
            continue
        j_old = max(valid_old)  # oldest observed slot = highest k
        j_new = 0
        if j_old == j_new:
            continue
        mv_new, mv_old = mv[i, j_new], mv[i, j_old]
        age_new, age_old = age[i, j_new], age[i, j_old]
        age_diff = age_new - age_old
        if age_diff <= 0:
            continue
        out[i] = math.log(mv_new / mv_old) / age_diff
    return out


def _padj_interceptions_recent_minus_mean(df):
    n = len(df)
    M = _slot_matrix(df, "PAdj Interceptions")
    obs = ~np.isnan(M)
    has = obs.any(axis=1)
    first = np.argmax(obs, axis=1)
    v_recent = np.where(has, M[np.arange(n), first], np.nan)

    sums = np.where(obs, M, 0.0).sum(axis=1)
    cnt = obs.sum(axis=1)
    mean = np.where(cnt > 0, sums / np.maximum(cnt, 1), np.nan)
    return v_recent - mean


def _def_duel_win_drawdown_from_peak(df):
    M = _slot_matrix(df, "Defensive duels won, %")
    obs = ~np.isnan(M)
    has = obs.any(axis=1)
    peak = np.where(obs, M, -np.inf).max(axis=1)
    peak = np.where(has, peak, np.nan)
    s1 = M[:, 0]
    return peak - s1


def _mean_of_pairwise_product_over_100(df, stem_a, stem_b):
    A = _slot_matrix(df, stem_a)
    B = _slot_matrix(df, stem_b)
    both = ~np.isnan(A) & ~np.isnan(B)
    prod = np.where(both, A * B / 100.0, 0.0)
    cnt = both.sum(axis=1)
    return np.where(cnt > 0, prod.sum(axis=1) / np.maximum(cnt, 1), np.nan)


def _regular_starter_seasons_count(df):
    M = _slot_matrix(df, "minutes")
    obs = ~np.isnan(M)
    has = obs.any(axis=1)
    qual = obs & (np.where(obs, M, 0.0) >= 1500)
    count = qual.sum(axis=1).astype(float)
    return np.where(has, count, np.nan)


def build_derived_features(df):
    n = len(df)
    result = {}

    result["mv_growth_per_age_year_observed"] = _mv_growth_per_age_year(df)
    result["padj_interceptions_recent_minus_mean"] = _padj_interceptions_recent_minus_mean(df)
    result["def_duel_win_drawdown_from_peak"] = _def_duel_win_drawdown_from_peak(df)
    result["def_duels_won_per90_mean_observed"] = _mean_of_pairwise_product_over_100(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )
    result["regular_starter_seasons_count"] = _regular_starter_seasons_count(df)
    result["successful_final_third_passes_per90_mean"] = _mean_of_pairwise_product_over_100(
        df, "Passes to final third per 90", "Accurate passes to final third, %"
    )

    return pd.DataFrame(
        {k: np.asarray(v, dtype=float).reshape(n) for k, v in result.items()},
        index=df.index,
    )