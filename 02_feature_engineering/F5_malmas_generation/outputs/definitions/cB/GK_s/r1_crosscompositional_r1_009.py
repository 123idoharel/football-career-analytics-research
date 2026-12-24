def _safe_divide(numerator, denominator):
    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    result = pd.Series(np.nan, index=numerator.index, dtype="float64")
    valid = denominator.notna() & (denominator > 0) & numerator.notna()
    result.loc[valid] = numerator.loc[valid] / denominator.loc[valid]
    return result


def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def derive_goalkeeper_features(df):
    required = [
        "inj_days_out", "inj_count",
        "Exits per 90", "Shots against per 90",
        "Aerial duels per 90", "Aerial duels won, %",
        "Long passes per 90", "Average long pass length, m",
        "Vertical passes per 90", "Accurate vertical passes, %",
        "Accurate short / medium passes, %", "Accurate long passes, %",
        "Successful defensive actions per 90",
        "minutes", "matches",
    ]
    missing = _check_columns(df, required)
    if missing:
        raise ValueError(f"Missing required base columns: {missing}")

    out = pd.DataFrame(index=df.index)

    inj_days_out = _numeric_col(df, "inj_days_out")
    inj_count = _numeric_col(df, "inj_count")
    out["injury_days_per_spell"] = _safe_divide(inj_days_out, inj_count)

    exits = _numeric_col(df, "Exits per 90")
    shots_against = _numeric_col(df, "Shots against per 90")
    out["sweeping_exits_per_shot_faced"] = _safe_divide(exits, shots_against)

    aerial_per_90 = _numeric_col(df, "Aerial duels per 90")
    aerial_won_pct = _numeric_col(df, "Aerial duels won, %")
    out["aerial_duels_won_per_90"] = aerial_per_90 * aerial_won_pct / 100

    long_passes = _numeric_col(df, "Long passes per 90")
    long_pass_len = _numeric_col(df, "Average long pass length, m")
    out["long_pass_territorial_reach_per_90"] = long_passes * long_pass_len

    vert_passes = _numeric_col(df, "Vertical passes per 90")
    vert_acc = _numeric_col(df, "Accurate vertical passes, %")
    out["successful_vertical_passes_per_90"] = vert_passes * vert_acc / 100

    short_acc = _numeric_col(df, "Accurate short / medium passes, %")
    long_acc = _numeric_col(df, "Accurate long passes, %")
    out["long_range_accuracy_drop_off"] = short_acc - long_acc

    def_actions = _numeric_col(df, "Successful defensive actions per 90")
    out["defensive_actions_per_shot_faced"] = _safe_divide(def_actions, shots_against)

    minutes = _numeric_col(df, "minutes")
    matches = _numeric_col(df, "matches")
    out["minutes_per_appearance"] = _safe_divide(minutes, matches)

    return out