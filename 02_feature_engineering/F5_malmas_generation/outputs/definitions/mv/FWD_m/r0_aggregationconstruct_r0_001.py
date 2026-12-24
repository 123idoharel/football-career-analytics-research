def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _check_required_columns(df, required_columns):
    missing = [c for c in required_columns if c not in df.columns]
    return missing


def _progressive_passes_trend_vs_history(df):
    cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    s1 = _get_numeric_column(df, cols[0])
    prior = pd.concat([_get_numeric_column(df, c) for c in cols[1:]], axis=1)
    prior_count = prior.notna().sum(axis=1)
    prior_mean = prior.mean(axis=1, skipna=True)
    result = s1 - prior_mean
    result = result.where((s1.notna()) & (prior_count >= 1))
    return result.rename("progressive_passes_trend_vs_history")


def _minutes_weighted_xG_per_90_history(df):
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    min_cols = [f"minutes_s{k}" for k in range(1, 6)]
    weighted_terms = []
    minute_terms = []
    for xg_c, min_c in zip(xg_cols, min_cols):
        xg = _get_numeric_column(df, xg_c)
        mins = _get_numeric_column(df, min_c)
        observed = xg.notna() & mins.notna()
        weighted_terms.append((xg * mins).where(observed))
        minute_terms.append(mins.where(observed))
    numerator = pd.concat(weighted_terms, axis=1).sum(axis=1, skipna=True, min_count=1)
    denominator = pd.concat(minute_terms, axis=1).sum(axis=1, skipna=True, min_count=1)
    result = numerator / denominator.where(denominator != 0)
    return result.rename("minutes_weighted_xG_per_90_history")


def _finishing_overperformance_s1(df):
    goals = _get_numeric_column(df, "Goals per 90_s1")
    xg = _get_numeric_column(df, "xG per 90_s1")
    return (goals - xg).rename("finishing_overperformance_s1")


def _chance_creation_overperformance_s1(df):
    assists = _get_numeric_column(df, "Assists per 90_s1")
    xa = _get_numeric_column(df, "xA per 90_s1")
    return (assists - xa).rename("chance_creation_overperformance_s1")


def _pass_completion_consistency_history(df):
    cols = [f"Accurate passes, %_s{k}" for k in range(1, 6)]
    values = pd.concat([_get_numeric_column(df, c) for c in cols], axis=1)
    result = values.std(axis=1, ddof=1, skipna=True)
    result = result.where(values.notna().sum(axis=1) >= 2)
    return result.rename("pass_completion_consistency_history")


def _mean_injury_days_out_history(df):
    cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    values = pd.concat([_get_numeric_column(df, c) for c in cols], axis=1)
    result = values.mean(axis=1, skipna=True)
    return result.rename("mean_injury_days_out_history")


def _market_value_momentum_s1(df):
    start = _get_numeric_column(df, "mv_season_start_eur_s1")
    end = _get_numeric_column(df, "mv_season_end_eur_s1")
    start_pos = start.where(start > 0)
    end_pos = end.where(end > 0)
    result = np.log(end_pos) - np.log(start_pos)
    return pd.Series(result, index=df.index, dtype=float).rename("market_value_momentum_s1")


def _league_tier_step_s1_vs_s2(df):
    t1 = _get_numeric_column(df, "tier_s1")
    t2 = _get_numeric_column(df, "tier_s2")
    return (t1 - t2).rename("league_tier_step_s1_vs_s2")


def _aerial_wins_per_90_history(df):
    products = []
    for k in range(1, 6):
        duels = _get_numeric_column(df, f"Aerial duels per 90_s{k}")
        won_pct = _get_numeric_column(df, f"Aerial duels won, %_s{k}")
        both = duels.notna() & won_pct.notna()
        products.append((duels * won_pct / 100.0).where(both))
    values = pd.concat(products, axis=1)
    result = values.mean(axis=1, skipna=True)
    return result.rename("aerial_wins_per_90_history")


def _successful_dribbles_per_90_s1(df):
    dribbles = _get_numeric_column(df, "Dribbles per 90_s1")
    success = _get_numeric_column(df, "Successful dribbles, %_s1")
    return (dribbles * success / 100.0).rename("successful_dribbles_per_90_s1")


def build_derived_features(df):
    required = [
        "Progressive passes per 90_s1", "Progressive passes per 90_s2",
        "Progressive passes per 90_s3", "Progressive passes per 90_s4",
        "Progressive passes per 90_s5",
        "xG per 90_s1", "xG per 90_s2", "xG per 90_s3", "xG per 90_s4", "xG per 90_s5",
        "minutes_s1", "minutes_s2", "minutes_s3", "minutes_s4", "minutes_s5",
        "Goals per 90_s1", "Assists per 90_s1", "xA per 90_s1",
        "Accurate passes, %_s1", "Accurate passes, %_s2", "Accurate passes, %_s3",
        "Accurate passes, %_s4", "Accurate passes, %_s5",
        "inj_days_out_s1", "inj_days_out_s2", "inj_days_out_s3",
        "inj_days_out_s4", "inj_days_out_s5",
        "mv_season_start_eur_s1", "mv_season_end_eur_s1",
        "tier_s1", "tier_s2",
        "Aerial duels per 90_s1", "Aerial duels won, %_s1",
        "Aerial duels per 90_s2", "Aerial duels won, %_s2",
        "Aerial duels per 90_s3", "Aerial duels won, %_s3",
        "Aerial duels per 90_s4", "Aerial duels won, %_s4",
        "Aerial duels per 90_s5", "Aerial duels won, %_s5",
        "Dribbles per 90_s1", "Successful dribbles, %_s1",
    ]
    _check_required_columns(df, required)

    features = [
        _progressive_passes_trend_vs_history(df),
        _minutes_weighted_xG_per_90_history(df),
        _finishing_overperformance_s1(df),
        _chance_creation_overperformance_s1(df),
        _pass_completion_consistency_history(df),
        _mean_injury_days_out_history(df),
        _market_value_momentum_s1(df),
        _league_tier_step_s1_vs_s2(df),
        _aerial_wins_per_90_history(df),
        _successful_dribbles_per_90_s1(df),
    ]
    result = pd.concat(features, axis=1)
    result.index = df.index
    return result