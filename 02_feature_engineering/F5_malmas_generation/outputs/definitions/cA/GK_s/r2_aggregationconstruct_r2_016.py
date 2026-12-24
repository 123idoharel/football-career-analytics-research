def _get_numeric_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col_name], errors="coerce")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def derive_features(df):
    required_columns = [
        "Vertical passes per 90",
        "Passes per 90",
        "Accurate vertical passes, %",
        "Aerial duels per 90",
        "Aerial duels won, %",
        "Average long pass length, m",
        "Long passes per 90",
        "Successful defensive actions per 90",
        "Shots against per 90",
        "Conceded goals per 90",
        "xG against per 90",
    ]

    missing = [c for c in required_columns if c not in df.columns]

    vertical_per_90 = _get_numeric_column(df, "Vertical passes per 90")
    passes_per_90 = _get_numeric_column(df, "Passes per 90")
    accurate_vertical_pct = _get_numeric_column(df, "Accurate vertical passes, %")
    aerial_duels_per_90 = _get_numeric_column(df, "Aerial duels per 90")
    aerial_won_pct = _get_numeric_column(df, "Aerial duels won, %")
    avg_long_pass_len = _get_numeric_column(df, "Average long pass length, m")
    long_passes_per_90 = _get_numeric_column(df, "Long passes per 90")
    successful_def_actions = _get_numeric_column(df, "Successful defensive actions per 90")
    shots_against_per_90 = _get_numeric_column(df, "Shots against per 90")
    conceded_goals_per_90 = _get_numeric_column(df, "Conceded goals per 90")
    xg_against_per_90 = _get_numeric_column(df, "xG against per 90")

    result = pd.DataFrame(index=df.index)

    result["vertical_pass_share_of_passing"] = _safe_divide(
        vertical_per_90, passes_per_90
    )

    result["completed_vertical_passes_per_90"] = (
        vertical_per_90 * accurate_vertical_pct / 100
    )

    result["aerial_duels_won_per_90"] = (
        aerial_duels_per_90 * aerial_won_pct / 100
    )

    result["long_pass_distance_per_90"] = (
        avg_long_pass_len * long_passes_per_90
    )

    result["defensive_actions_per_shot_faced"] = _safe_divide(
        successful_def_actions, shots_against_per_90
    )

    result["goals_conceded_to_xg_against_ratio"] = _safe_divide(
        conceded_goals_per_90, xg_against_per_90
    )

    return result