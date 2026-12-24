SLOT_COUNT = 5


def _to_float_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, prefix):
    n = len(df)
    vals = np.full((n, SLOT_COUNT), np.nan, dtype=float)
    for k in range(1, SLOT_COUNT + 1):
        vals[:, k - 1] = _to_float_series(df, f"{prefix}_s{k}").to_numpy()
    return vals


def _masked(vals):
    mask = ~np.isnan(vals)
    v0 = np.where(mask, vals, 0.0)
    n = mask.sum(axis=1)
    return mask, v0, n


def _mean_observed(vals):
    mask, v0, n = _masked(vals)
    nsafe = np.where(n > 0, n, 1).astype(float)
    mean = v0.sum(axis=1) / nsafe
    return np.where(n > 0, mean, np.nan)


def _slope(vals, t):
    # Least-squares slope of values vs t over observed slots only.
    mask, v0, n = _masked(vals)
    mf = mask.astype(float)
    nsafe = np.where(n > 0, n, 1).astype(float)
    tm = (mf * t[None, :]).sum(axis=1) / nsafe
    ym = v0.sum(axis=1) / nsafe
    dt = t[None, :] - tm[:, None]
    dy = np.where(mask, vals - ym[:, None], 0.0)
    cov = (mf * dt * dy).sum(axis=1)
    var = (mf * dt * dt).sum(axis=1)
    ok = (n >= 2) & (var > 0)
    varsafe = np.where(ok, var, 1.0)
    return np.where(ok, cov / varsafe, np.nan)


def build_derived_features(df):
    out = {}
    n_rows = len(df)
    # Time index: s1 -> t=-1, ..., s5 -> t=-5 (most recent carries largest t)
    t_vec = -np.arange(1, SLOT_COUNT + 1, dtype=float)

    # 1) Defensive duels won, %
    duels = _slot_matrix(df, "Defensive duels won, %")
    out["def_duels_won_mean_observed"] = pd.Series(_mean_observed(duels), index=df.index)
    out["def_duels_won_trend_slope"] = pd.Series(_slope(duels, t_vec), index=df.index)

    # 2) PAdj Interceptions
    padj = _slot_matrix(df, "PAdj Interceptions")
    out["padj_interceptions_mean_observed"] = pd.Series(_mean_observed(padj), index=df.index)

    # 3) tier_s1..s5
    tiers = _slot_matrix(df, "tier")
    tmask, _, tn = _masked(tiers)
    tier_min = np.where(tmask, tiers, np.inf).min(axis=1)
    out["tier_best_observed"] = pd.Series(np.where(tn > 0, tier_min, np.nan), index=df.index)

    # tier_s1 minus tier of oldest observed slot (among s2..s5); requires s1 observed
    # and at least one older observed slot.
    older_mask = tmask[:, 1:]                      # columns s2..s5
    has_older = older_mask.any(axis=1)
    rev_pos = np.argmax(older_mask[:, ::-1], axis=1)
    oldest_col = (SLOT_COUNT - 1) - rev_pos        # index in full 0..4 array
    oldest_tier = tiers[np.arange(n_rows), oldest_col]
    s1_obs = tmask[:, 0]
    tier_change = tiers[:, 0] - oldest_tier
    valid = s1_obs & has_older
    out["tier_change_oldest_to_recent"] = pd.Series(
        np.where(valid, tier_change, np.nan), index=df.index
    )

    # 4) Successful defensive actions per 90
    sdef = _slot_matrix(df, "Successful defensive actions per 90")
    out["succ_def_actions_trend_slope"] = pd.Series(_slope(sdef, t_vec), index=df.index)

    # 5) minutes_s1 / matches_s1
    minutes = _to_float_series(df, "minutes_s1")
    matches = _to_float_series(df, "matches_s1")
    m_ok = matches.notna() & (matches != 0) & minutes.notna()
    m_safe = matches.where(m_ok, 1.0)
    out["minutes_per_appearance_s1"] = (minutes / m_safe).where(m_ok, np.nan)

    # 6) log1p of cumulative injury days over observed slots
    inj = _slot_matrix(df, "inj_days_out")
    imask, iv0, in_ = _masked(inj)
    inj_sum = np.where(in_ > 0, iv0.sum(axis=1), np.nan)
    inj_valid = np.where(np.isnan(inj_sum) | (inj_sum <= -1), np.nan, inj_sum)
    out["inj_days_out_log_cumulative"] = pd.Series(np.log1p(inj_valid), index=df.index)

    # 7) Squared distance of age_s1 from defender peak 27
    age = _to_float_series(df, "age_s1")
    out["age_distance_from_defender_peak"] = (age - 27.0) ** 2

    # 8) Accurate passes, % mean over observed slots
    passes = _slot_matrix(df, "Accurate passes, %")
    out["pass_accuracy_mean_observed"] = pd.Series(_mean_observed(passes), index=df.index)

    return pd.DataFrame(out, index=df.index)