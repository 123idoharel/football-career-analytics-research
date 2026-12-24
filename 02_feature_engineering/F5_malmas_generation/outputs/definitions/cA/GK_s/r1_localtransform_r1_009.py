def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def engineer_features(df):
    prevented_goals_per_90 = _numeric_column(df, "Prevented goals per 90")
    shots_against_per_90 = _numeric_column(df, "Shots against per 90")
    xg_against_per_90 = _numeric_column(df, "xG against per 90")
    vertical_passes_per_90 = _numeric_column(df, "Vertical passes per 90")
    passes_per_90 = _numeric_column(df, "Passes per 90")
    accurate_passes_pct = _numeric_column(df, "Accurate passes, %")
    inj_max_days = _numeric_column(df, "inj_max_days")
    inj_days_out = _numeric_column(df, "inj_days_out")
    minutes = _numeric_column(df, "minutes")

    result = pd.DataFrame(index=df.index)

    result["prevented_goals_per_shot_faced"] = _safe_ratio(
        prevented_goals_per_90, shots_against_per_90
    )

    result["chance_quality_faced_per_shot"] = _safe_ratio(
        xg_against_per_90, shots_against_per_90
    )

    result["vertical_pass_share_of_total"] = _safe_ratio(
        vertical_passes_per_90, passes_per_90
    )

    result["completed_passes_per_90"] = passes_per_90 * accurate_passes_pct / 100.0

    result["longest_injury_share_of_days_out"] = _safe_ratio(
        inj_max_days, inj_days_out
    )

    result["injury_days_per_1000_minutes"] = _safe_ratio(
        inj_days_out, minutes
    ) * 1000.0

    return result[
        [
            "prevented_goals_per_shot_faced",
            "chance_quality_faced_per_shot",
            "vertical_pass_share_of_total",
            "completed_passes_per_90",
            "longest_injury_share_of_days_out",
            "injury_days_per_1000_minutes",
        ]
    ]