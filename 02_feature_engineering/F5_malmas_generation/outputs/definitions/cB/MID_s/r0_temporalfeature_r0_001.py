def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    # market_value_momentum
    cols = ["mv_start_eur", "mv_end_eur"]
    if _has_columns(df, cols):
        start = _numeric_column(df, "mv_start_eur")
        end = _numeric_column(df, "mv_end_eur")
        out["market_value_momentum"] = _safe_divide(end, start) - 1
    else:
        out["market_value_momentum"] = _nan_series(index)

    # injury_concentration_share
    cols = ["inj_max_days", "inj_days_out"]
    if _has_columns(df, cols):
        max_days = _numeric_column(df, "inj_max_days")
        days_out = _numeric_column(df, "inj_days_out")
        out["injury_concentration_share"] = _safe_divide(max_days, days_out)
    else:
        out["injury_concentration_share"] = _nan_series(index)

    # minutes_per_appearance
    cols = ["minutes", "matches"]
    if _has_columns(df, cols):
        minutes = _numeric_column(df, "minutes")
        matches = _numeric_column(df, "matches")
        out["minutes_per_appearance"] = _safe_divide(minutes, matches)
    else:
        out["minutes_per_appearance"] = _nan_series(index)

    # tier_relative_attacking_percentile
    cols = ["Successful attacking actions per 90", "tier"]
    if _has_columns(df, cols):
        attack = _numeric_column(df, "Successful attacking actions per 90")
        tier = df["tier"]
        ranked = attack.groupby(tier).rank(pct=True)
        out["tier_relative_attacking_percentile"] = ranked.reindex(index)
    else:
        out["tier_relative_attacking_percentile"] = _nan_series(index)

    # attacking_action_share
    cols = ["Successful attacking actions per 90", "Successful defensive actions per 90"]
    if _has_columns(df, cols):
        attack = _numeric_column(df, "Successful attacking actions per 90")
        defense = _numeric_column(df, "Successful defensive actions per 90")
        total = attack + defense
        out["attacking_action_share"] = _safe_divide(attack, total)
    else:
        out["attacking_action_share"] = _nan_series(index)

    # average_shot_quality
    cols = ["xG per 90", "Shots per 90"]
    if _has_columns(df, cols):
        xg = _numeric_column(df, "xG per 90")
        shots = _numeric_column(df, "Shots per 90")
        out["average_shot_quality"] = _safe_divide(xg, shots)
    else:
        out["average_shot_quality"] = _nan_series(index)

    # chance_quality_per_key_pass
    cols = ["xA per 90", "Key passes per 90"]
    if _has_columns(df, cols):
        xa = _numeric_column(df, "xA per 90")
        key = _numeric_column(df, "Key passes per 90")
        out["chance_quality_per_key_pass"] = _safe_divide(xa, key)
    else:
        out["chance_quality_per_key_pass"] = _nan_series(index)

    # finishing_over_expectation
    cols = ["Goals per 90", "xG per 90"]
    if _has_columns(df, cols):
        goals = _numeric_column(df, "Goals per 90")
        xg = _numeric_column(df, "xG per 90")
        out["finishing_over_expectation"] = goals - xg
    else:
        out["finishing_over_expectation"] = _nan_series(index)

    # progressive_carry_share
    cols = ["Progressive runs per 90", "Progressive passes per 90"]
    if _has_columns(df, cols):
        runs = _numeric_column(df, "Progressive runs per 90")
        passes = _numeric_column(df, "Progressive passes per 90")
        total = runs + passes
        out["progressive_carry_share"] = _safe_divide(runs, total)
    else:
        out["progressive_carry_share"] = _nan_series(index)

    # completed_penalty_area_passes_per_90
    cols = ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]
    if _has_columns(df, cols):
        volume = _numeric_column(df, "Passes to penalty area per 90")
        accuracy = _numeric_column(df, "Accurate passes to penalty area, %")
        out["completed_penalty_area_passes_per_90"] = volume * accuracy / 100
    else:
        out["completed_penalty_area_passes_per_90"] = _nan_series(index)

    return out