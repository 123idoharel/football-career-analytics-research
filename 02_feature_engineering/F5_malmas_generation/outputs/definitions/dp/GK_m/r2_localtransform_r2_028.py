def _get_numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom_ok = denominator.where(denominator > 0)
    return numerator / denom_ok


def _derive_market_value_drift_into_transfer(df):
    mv_pre = _get_numeric_column(df, "mv_pre_transfer_eur")
    mv_s1 = _get_numeric_column(df, "mv_season_start_eur_s1")
    return _safe_divide(mv_pre, mv_s1).rename("market_value_drift_into_transfer")


def _derive_market_value_momentum_s1_vs_s2(df):
    mv_s1 = _get_numeric_column(df, "mv_season_start_eur_s1")
    mv_s2 = _get_numeric_column(df, "mv_season_start_eur_s2")
    ratio = _safe_divide(mv_s1, mv_s2)
    return (ratio - 1.0).rename("market_value_momentum_s1_vs_s2")


def _derive_clean_sheet_rate_recency_weighted_mean(df):
    numerator = pd.Series(0.0, index=df.index, dtype="float64")
    denominator = pd.Series(0.0, index=df.index, dtype="float64")
    for k in range(1, 6):
        rate = _get_numeric_column(df, f"clean_sheet_rate_s{k}")
        weight = 0.6 ** (k - 1)
        observed = rate.notna()
        numerator = numerator + (rate.fillna(0.0) * weight)
        denominator = denominator + observed.astype("float64") * weight
    result = numerator / denominator.where(denominator > 0)
    return result.rename("clean_sheet_rate_recency_weighted_mean")


def _derive_career_club_moves_per_year_of_age(df):
    moves = _get_numeric_column(df, "tm_prior_move_count_s1")
    age = _get_numeric_column(df, "age_s1")
    return _safe_divide(moves, age).rename("career_club_moves_per_year_of_age")


def _derive_injury_severity_days_per_spell_s1(df):
    days_out = _get_numeric_column(df, "inj_days_out_s1")
    spells = _get_numeric_column(df, "inj_count_s1")
    return _safe_divide(days_out, spells).rename("injury_severity_days_per_spell_s1")


def _derive_defensive_actions_per_shot_faced_s1(df):
    actions = _get_numeric_column(df, "Successful defensive actions per 90_s1")
    shots = _get_numeric_column(df, "Shots against per 90_s1")
    return _safe_divide(actions, shots).rename("defensive_actions_per_shot_faced_s1")


def derive_goalkeeper_features(df):
    feature_parts = [
        _derive_market_value_drift_into_transfer(df),
        _derive_market_value_momentum_s1_vs_s2(df),
        _derive_clean_sheet_rate_recency_weighted_mean(df),
        _derive_career_club_moves_per_year_of_age(df),
        _derive_injury_severity_days_per_spell_s1(df),
        _derive_defensive_actions_per_shot_faced_s1(df),
    ]
    result = pd.concat(feature_parts, axis=1)
    result.index = df.index
    return result