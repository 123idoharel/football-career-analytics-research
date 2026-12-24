SLOTS = range(1, 6)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _slot_matrix(df, template):
    """Return a float matrix of slot columns (k=1..5), or None if any column is missing."""
    cols = [template.format(k=k) for k in SLOTS]
    if any(c not in df.columns for c in cols):
        return None
    data = {c: pd.to_numeric(df[c], errors="coerce").astype(float) for c in cols}
    return pd.DataFrame(data, index=df.index)


def _safe_ratio(num, den):
    """Element-wise num / den, returning NaN where den is 0 or NaN."""
    den_safe = den.where(den != 0)
    return num / den_safe


def _paired_sums(a, b):
    """Sums of a and b over slots where both are non-null, plus the count of such slots."""
    mask = a.notna() & b.notna()
    a_m = a.where(mask)
    b_m = b.where(mask)
    sum_a = a_m.sum(axis=1, min_count=1)
    sum_b = b_m.sum(axis=1, min_count=1)
    n = mask.sum(axis=1)
    return sum_a, sum_b, n


def _feat_market_value_log_observed_mean(df):
    mat = _slot_matrix(df, "mv_end_eur_s{k}")
    if mat is None:
        return _nan_series(df.index)
    valid = mat.where(mat > -1)
    logged = pd.DataFrame(np.log1p(valid.values), index=df.index, columns=valid.columns)
    return logged.mean(axis=1, skipna=True)


def _feat_top_tier_minutes_share(df):
    minutes = _slot_matrix(df, "minutes_s{k}")
    tier = _slot_matrix(df, "tier_s{k}")
    if minutes is None or tier is None:
        return _nan_series(df.index)
    both = minutes.notna() & tier.notna()
    denom = minutes.where(both).sum(axis=1, min_count=1)
    top_mask = both & (tier == 1)
    numer = minutes.where(top_mask).sum(axis=1, min_count=1)
    return _safe_ratio(numer, denom)


def _feat_penalty_area_pass_quality_volume_weighted(df):
    passes = _slot_matrix(df, "Passes to penalty area per 90_s{k}")
    acc = _slot_matrix(df, "Accurate passes to penalty area, %_s{k}")
    if passes is None or acc is None:
        return _nan_series(df.index)
    both = passes.notna() & acc.notna()
    successful = (passes * acc / 100.0).where(both)
    total_volume = passes.where(both)
    numer = successful.sum(axis=1, min_count=1)
    denom = total_volume.sum(axis=1, min_count=1)
    return _safe_ratio(numer, denom)


def _feat_long_pass_share_pooled(df):
    long_m = _slot_matrix(df, "Long passes per 90_s{k}")
    pass_m = _slot_matrix(df, "Passes per 90_s{k}")
    if long_m is None or pass_m is None:
        return _nan_series(df.index)
    sum_long, sum_pass, _ = _paired_sums(long_m, pass_m)
    return _safe_ratio(sum_long, sum_pass)


def _feat_injury_free_season_share(df):
    inj = _slot_matrix(df, "inj_count_s{k}")
    if inj is None:
        return _nan_series(df.index)
    observed = inj.notna()
    n_obs = observed.sum(axis=1).astype(float).where(lambda x: x > 0)
    zero_count = ((inj == 0) & observed).sum(axis=1).astype(float)
    return zero_count / n_obs


def _feat_interception_share_of_defensive_actions_pooled(df):
    inter = _slot_matrix(df, "Interceptions per 90_s{k}")
    succ = _slot_matrix(df, "Successful defensive actions per 90_s{k}")
    if inter is None or succ is None:
        return _nan_series(df.index)
    sum_inter, sum_succ, _ = _paired_sums(inter, succ)
    return _safe_ratio(sum_inter, sum_succ)


def _feat_fouls_per_defensive_duel_pooled(df):
    fouls = _slot_matrix(df, "Fouls per 90_s{k}")
    duels = _slot_matrix(df, "Defensive duels per 90_s{k}")
    if fouls is None or duels is None:
        return _nan_series(df.index)
    sum_fouls, sum_duels, _ = _paired_sums(fouls, duels)
    return _safe_ratio(sum_fouls, sum_duels)


def _feat_pass_length_observed_mean(df):
    mat = _slot_matrix(df, "Average pass length, m_s{k}")
    if mat is None:
        return _nan_series(df.index)
    return mat.mean(axis=1, skipna=True)


def _feat_prior_moves_per_observed_season(df):
    if "tm_prior_move_count_s1" not in df.columns:
        return _nan_series(df.index)
    minutes = _slot_matrix(df, "minutes_s{k}")
    if minutes is None:
        return _nan_series(df.index)
    moves = pd.to_numeric(df["tm_prior_move_count_s1"], errors="coerce").astype(float)
    n_obs = minutes.notna().sum(axis=1).astype(float).where(lambda x: x > 0)
    return _safe_ratio(moves, n_obs)


def derive_features(df):
    feature_funcs = {
        "market_value_log_observed_mean": _feat_market_value_log_observed_mean,
        "top_tier_minutes_share": _feat_top_tier_minutes_share,
        "penalty_area_pass_quality_volume_weighted": _feat_penalty_area_pass_quality_volume_weighted,
        "long_pass_share_pooled": _feat_long_pass_share_pooled,
        "injury_free_season_share": _feat_injury_free_season_share,
        "interception_share_of_defensive_actions_pooled": _feat_interception_share_of_defensive_actions_pooled,
        "fouls_per_defensive_duel_pooled": _feat_fouls_per_defensive_duel_pooled,
        "pass_length_observed_mean": _feat_pass_length_observed_mean,
        "prior_moves_per_observed_season": _feat_prior_moves_per_observed_season,
    }
    out = {}
    for name, func in feature_funcs.items():
        out[name] = func(df).astype(float)
    return pd.DataFrame(out, index=df.index)