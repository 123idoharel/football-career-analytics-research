def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    # Denominators that are not strictly positive (zero, negative, or NaN)
    # become NaN, so the division never produces inf and never raises warnings.
    valid_den = denominator.where(denominator > 0)
    return numerator / valid_den


def _missing_inputs(df, required):
    return [col for col in required if col not in df.columns]


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def compute_derived_features(df):
    feature_specs = {
        "progressive_carry_share": ["Progressive runs per 90", "Progressive passes per 90"],
        "xA_per_key_pass": ["xA per 90", "Key passes per 90"],
        "goal_overperformance_ratio": ["Goals per 90", "xG per 90"],
        "progressive_pass_share": ["Progressive passes per 90", "Passes per 90"],
        "minutes_per_appearance": ["minutes", "matches"],
        "aerial_share_of_duels": ["Aerial duels per 90", "Duels per 90"],
        "defensive_to_attacking_action_balance": [
            "Successful defensive actions per 90",
            "Successful attacking actions per 90",
        ],
        "injury_days_per_appearance": ["inj_days_out", "matches"],
        "long_pass_directness_share": ["Long passes per 90", "Passes per 90"],
        "age_dev_from_tier_median": ["age", "tier"],
    }

    result = pd.DataFrame(index=df.index)

    for name, required in feature_specs.items():
        if _missing_inputs(df, required):
            result[name] = _nan_series(df, name)

    if "progressive_carry_share" not in result.columns:
        runs = _numeric_column(df, "Progressive runs per 90")
        passes = _numeric_column(df, "Progressive passes per 90")
        den = runs + passes
        result["progressive_carry_share"] = _safe_divide(runs, den)

    if "xA_per_key_pass" not in result.columns:
        xa = _numeric_column(df, "xA per 90")
        key = _numeric_column(df, "Key passes per 90")
        result["xA_per_key_pass"] = _safe_divide(xa, key)

    if "goal_overperformance_ratio" not in result.columns:
        goals = _numeric_column(df, "Goals per 90")
        xg = _numeric_column(df, "xG per 90")
        result["goal_overperformance_ratio"] = _safe_divide(goals, xg)

    if "progressive_pass_share" not in result.columns:
        prog = _numeric_column(df, "Progressive passes per 90")
        passes = _numeric_column(df, "Passes per 90")
        result["progressive_pass_share"] = _safe_divide(prog, passes)

    if "minutes_per_appearance" not in result.columns:
        minutes = _numeric_column(df, "minutes")
        matches = _numeric_column(df, "matches")
        result["minutes_per_appearance"] = _safe_divide(minutes, matches)

    if "aerial_share_of_duels" not in result.columns:
        aerial = _numeric_column(df, "Aerial duels per 90")
        duels = _numeric_column(df, "Duels per 90")
        result["aerial_share_of_duels"] = _safe_divide(aerial, duels)

    if "defensive_to_attacking_action_balance" not in result.columns:
        defensive = _numeric_column(df, "Successful defensive actions per 90")
        attacking = _numeric_column(df, "Successful attacking actions per 90")
        den = defensive + attacking
        result["defensive_to_attacking_action_balance"] = _safe_divide(defensive, den)

    if "injury_days_per_appearance" not in result.columns:
        inj = _numeric_column(df, "inj_days_out")
        matches = _numeric_column(df, "matches")
        result["injury_days_per_appearance"] = _safe_divide(inj, matches)

    if "long_pass_directness_share" not in result.columns:
        long_passes = _numeric_column(df, "Long passes per 90")
        passes = _numeric_column(df, "Passes per 90")
        result["long_pass_directness_share"] = _safe_divide(long_passes, passes)

    if "age_dev_from_tier_median" not in result.columns:
        age = _numeric_column(df, "age")
        tier = df["tier"]
        tier_median = age.groupby(tier).transform("median")
        result["age_dev_from_tier_median"] = age - tier_median

    return result