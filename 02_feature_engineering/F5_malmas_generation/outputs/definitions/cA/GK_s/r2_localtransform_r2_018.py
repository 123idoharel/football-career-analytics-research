def _safe_divide(numerator, denominator):
    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    valid = denominator > 0
    result = pd.Series(np.nan, index=numerator.index, dtype="float64")
    result[valid] = numerator[valid] / denominator[valid]
    return result


def derive_goalkeeper_features(df):
    required_columns = [
        "Prevented goals per 90",
        "xG against per 90",
        "Vertical passes per 90",
        "Accurate vertical passes, %",
        "Successful defensive actions per 90",
        "Shots against per 90",
    ]
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required base columns: {missing}")

    result = pd.DataFrame(index=df.index)

    prevented = pd.to_numeric(df["Prevented goals per 90"], errors="coerce")
    xg_against = pd.to_numeric(df["xG against per 90"], errors="coerce")
    result["prevented_goals_share_of_xg_against"] = _safe_divide(prevented, xg_against)

    vertical_passes = pd.to_numeric(df["Vertical passes per 90"], errors="coerce")
    vertical_accuracy = pd.to_numeric(df["Accurate vertical passes, %"], errors="coerce")
    result["successful_vertical_passes_per_90"] = vertical_passes * vertical_accuracy / 100.0

    def_actions = pd.to_numeric(df["Successful defensive actions per 90"], errors="coerce")
    shots_against = pd.to_numeric(df["Shots against per 90"], errors="coerce")
    result["defensive_actions_per_shot_faced"] = _safe_divide(def_actions, shots_against)

    return result