def _band_numeric(series, edges, labels):
    values = pd.to_numeric(series, errors="coerce")
    return pd.cut(values, bins=edges, labels=labels, right=True)


def build_midfielder_derived_features(df):
    inf = float("inf")
    specs = [
        (
            "possession_involvement_band",
            "Passes per 90",
            [-inf, 20, 35, 50, inf],
            ["recycler_low", "regular_involvement", "high_involvement", "possession_hub"],
        ),
        (
            "passing_security_band",
            "Accurate passes, %",
            [-inf, 75, 83, 90, inf],
            ["risky", "secure", "very_secure", "elite_security"],
        ),
        (
            "vertical_progression_band",
            "Progressive passes per 90",
            [-inf, 4, 7, 10, inf],
            ["low_progression", "moderate_progression", "high_progression", "elite_progression"],
        ),
        (
            "goal_conversion_band",
            "Goal conversion, %",
            [-inf, 0, 8, 15, inf],
            ["no_conversion", "low_conversion", "average_conversion", "clinical_conversion"],
        ),
        (
            "duel_success_band",
            "Duels won, %",
            [-inf, 42, 50, 57, inf],
            ["struggling_in_duels", "competitive_in_duels", "strong_in_duels", "dominant_in_duels"],
        ),
        (
            "aerial_contest_band",
            "Aerial duels won, %",
            [-inf, 30, 45, 60, inf],
            ["aerially_weak", "aerially_average", "aerially_strong", "aerial_specialist"],
        ),
        (
            "chance_quality_band",
            "xG per 90",
            [-inf, 0.03, 0.10, 0.18, inf],
            ["low_threat", "moderate_threat", "high_threat", "elite_threat"],
        ),
        (
            "chance_creation_band",
            "Key passes per 90",
            [-inf, 0.1, 0.25, 0.5, inf],
            ["non_creator", "occasional_creator", "regular_creator", "primary_creator"],
        ),
        (
            "division_level_group",
            "tier",
            [-inf, 2, 5, inf],
            ["top_division", "mid_division", "lower_division"],
        ),
    ]

    out = pd.DataFrame(index=df.index)
    for name, base_col, edges, labels in specs:
        if base_col in df.columns:
            out[name] = _band_numeric(df[base_col], edges, labels)
        else:
            out[name] = pd.Series(np.nan, index=df.index, dtype=object)
    return out