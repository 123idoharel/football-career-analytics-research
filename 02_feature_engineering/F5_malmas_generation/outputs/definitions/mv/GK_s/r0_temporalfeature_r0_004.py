def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _positive_log(series):
    return np.log(series.where(series > 0))


def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _within_season_valuation_momentum(df):
    start = _numeric_column(df, "mv_season_start_eur")
    end = _numeric_column(df, "mv_season_end_eur")
    return _positive_log(end) - _positive_log(start)


def _shot_stopping_over_expectation_per_xg(df):
    prevented = _numeric_column(df, "Prevented goals per 90")
    xg_against = _numeric_column(df, "xG against per 90")
    return _safe_divide(prevented, xg_against)


def _completed_long_passes_per_90(df):
    long_passes = _numeric_column(df, "Long passes per 90")
    accuracy = _numeric_column(df, "Accurate long passes, %")
    return long_passes * accuracy / 100


def _long_ball_share_of_distribution(df):
    long_passes = _numeric_column(df, "Long passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    return _safe_divide(long_passes, passes)


def _gk_age_peak_distance_sq(df):
    age = _numeric_column(df, "age")
    return (age - 28) ** 2


def _competitive_level_score(df):
    tier = _numeric_column(df, "tier")
    club_tier = _numeric_column(df, "club_tier")
    return tier + (club_tier - 1) / 4


def _exits_per_shot_faced(df):
    exits = _numeric_column(df, "Exits per 90")
    shots = _numeric_column(df, "Shots against per 90")
    return _safe_divide(exits, shots)


def _average_injury_spell_days(df):
    days_out = _numeric_column(df, "inj_days_out")
    count = _numeric_column(df, "inj_count")
    return _safe_divide(days_out, count)


def _minutes_per_appearance(df):
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    return _safe_divide(minutes, matches)


def derive_goalkeeper_features(df):
    feature_specs = [
        (
            "within_season_valuation_momentum",
            ["mv_season_start_eur", "mv_season_end_eur"],
            _within_season_valuation_momentum,
        ),
        (
            "shot_stopping_over_expectation_per_xg",
            ["Prevented goals per 90", "xG against per 90"],
            _shot_stopping_over_expectation_per_xg,
        ),
        (
            "completed_long_passes_per_90",
            ["Long passes per 90", "Accurate long passes, %"],
            _completed_long_passes_per_90,
        ),
        (
            "long_ball_share_of_distribution",
            ["Long passes per 90", "Passes per 90"],
            _long_ball_share_of_distribution,
        ),
        (
            "gk_age_peak_distance_sq",
            ["age"],
            _gk_age_peak_distance_sq,
        ),
        (
            "competitive_level_score",
            ["tier", "club_tier"],
            _competitive_level_score,
        ),
        (
            "exits_per_shot_faced",
            ["Exits per 90", "Shots against per 90"],
            _exits_per_shot_faced,
        ),
        (
            "average_injury_spell_days",
            ["inj_days_out", "inj_count"],
            _average_injury_spell_days,
        ),
        (
            "minutes_per_appearance",
            ["minutes", "matches"],
            _minutes_per_appearance,
        ),
    ]

    result = pd.DataFrame(index=df.index)

    for name, required_cols, builder in feature_specs:
        missing = _missing_columns(df, required_cols)
        if missing:
            result[name] = np.nan
            continue
        values = builder(df)
        result[name] = pd.Series(values, index=df.index).astype(float)

    return result