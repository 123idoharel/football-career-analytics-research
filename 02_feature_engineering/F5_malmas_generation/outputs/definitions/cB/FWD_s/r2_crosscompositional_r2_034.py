def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _positive(series):
    return series.where(series > 0)


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _log_market_premium_over_output(df):
    value = _positive(_numeric(df, "mv_end_eur"))
    involvement = _positive(_numeric(df, "xG per 90") + _numeric(df, "xA per 90"))
    return np.log(value) - np.log(involvement)


def _successful_progressive_actions_per90(df):
    passes = _numeric(df, "Progressive passes per 90")
    accuracy = _numeric(df, "Accurate progressive passes, %")
    runs = _numeric(df, "Progressive runs per 90")
    return passes * accuracy / 100 + runs


def _assist_conversion_of_shot_assists(df):
    assists = _numeric(df, "Assists per 90")
    shot_assists = _numeric(df, "Shot assists per 90")
    return _safe_divide(assists, shot_assists)


def _successful_smart_passes_per90(df):
    smart = _numeric(df, "Smart passes per 90")
    accuracy = _numeric(df, "Accurate smart passes, %")
    return smart * accuracy / 100


def _injury_days_per_1000_minutes(df):
    days = _numeric(df, "inj_days_out")
    minutes = _numeric(df, "minutes")
    return _safe_divide(days, minutes) * 1000


def _defensive_duels_won_per90(df):
    duels = _numeric(df, "Defensive duels per 90")
    won_pct = _numeric(df, "Defensive duels won, %")
    return duels * won_pct / 100


def _successful_crosses_per90(df):
    crosses = _numeric(df, "Crosses per 90")
    accuracy = _numeric(df, "Accurate crosses, %")
    return crosses * accuracy / 100


def _successful_vertical_passes_per90(df):
    passes = _numeric(df, "Vertical passes per 90")
    accuracy = _numeric(df, "Accurate vertical passes, %")
    return passes * accuracy / 100


def _long_ball_target_share_of_receptions(df):
    long_received = _numeric(df, "Received long passes per 90")
    received = _numeric(df, "Received passes per 90")
    return _safe_divide(long_received, received)


def _offensive_duels_won_per90(df):
    duels = _numeric(df, "Offensive duels per 90")
    won_pct = _numeric(df, "Offensive duels won, %")
    return duels * won_pct / 100


_FEATURE_SPECS = [
    (
        "log_market_premium_over_output",
        ["mv_end_eur", "xG per 90", "xA per 90"],
        _log_market_premium_over_output,
    ),
    (
        "successful_progressive_actions_per90",
        ["Progressive passes per 90", "Accurate progressive passes, %", "Progressive runs per 90"],
        _successful_progressive_actions_per90,
    ),
    (
        "assist_conversion_of_shot_assists",
        ["Shot assists per 90", "Assists per 90"],
        _assist_conversion_of_shot_assists,
    ),
    (
        "successful_smart_passes_per90",
        ["Smart passes per 90", "Accurate smart passes, %"],
        _successful_smart_passes_per90,
    ),
    (
        "injury_days_per_1000_minutes",
        ["minutes", "inj_days_out"],
        _injury_days_per_1000_minutes,
    ),
    (
        "defensive_duels_won_per90",
        ["Defensive duels per 90", "Defensive duels won, %"],
        _defensive_duels_won_per90,
    ),
    (
        "successful_crosses_per90",
        ["Crosses per 90", "Accurate crosses, %"],
        _successful_crosses_per90,
    ),
    (
        "successful_vertical_passes_per90",
        ["Vertical passes per 90", "Accurate vertical passes, %"],
        _successful_vertical_passes_per90,
    ),
    (
        "long_ball_target_share_of_receptions",
        ["Received long passes per 90", "Received passes per 90"],
        _long_ball_target_share_of_receptions,
    ),
    (
        "offensive_duels_won_per90",
        ["Offensive duels per 90", "Offensive duels won, %"],
        _offensive_duels_won_per90,
    ),
]


def engineer_features(df):
    out = pd.DataFrame(index=df.index)
    for name, base_columns, func in _FEATURE_SPECS:
        missing = [c for c in base_columns if c not in df.columns]
        if missing:
            out[name] = np.nan
            continue
        result = func(df)
        out[name] = pd.Series(result, index=df.index, dtype="float64")
    return out