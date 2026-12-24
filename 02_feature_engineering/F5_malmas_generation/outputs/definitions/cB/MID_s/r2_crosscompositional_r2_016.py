def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numerator, denominator):
    return numerator / denominator.where(denominator > 0)


def _tier_zscore(values, tier):
    grouped = values.groupby(tier)
    tier_mean = grouped.transform("mean")
    tier_std = grouped.transform("std")
    tier_std = tier_std.where(tier_std > 0)
    return (values - tier_mean) / tier_std


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    def has_cols(*cols):
        return all(c in df.columns for c in cols)

    # 1. directness_long_pass_share
    name = "directness_long_pass_share"
    if has_cols("Long passes per 90", "Passes per 90"):
        long_p = _numeric_series(df, "Long passes per 90")
        passes = _numeric_series(df, "Passes per 90")
        out[name] = _safe_ratio(long_p, passes)
    else:
        out[name] = np.nan

    # 2. tier_relative_progressive_pass_zscore
    name = "tier_relative_progressive_pass_zscore"
    if has_cols("Progressive passes per 90", "tier"):
        prog = _numeric_series(df, "Progressive passes per 90")
        out[name] = _tier_zscore(prog, df["tier"])
    else:
        out[name] = np.nan

    # 3. progression_by_carry_share
    name = "progression_by_carry_share"
    if has_cols("Progressive runs per 90", "Progressive passes per 90"):
        runs = _numeric_series(df, "Progressive runs per 90")
        prog = _numeric_series(df, "Progressive passes per 90")
        total = runs + prog
        out[name] = _safe_ratio(runs, total)
    else:
        out[name] = np.nan

    # 4. deep_completion_to_box_touch_ratio
    name = "deep_completion_to_box_touch_ratio"
    if has_cols("Deep completions per 90", "Touches in box per 90"):
        deep = _numeric_series(df, "Deep completions per 90")
        box = _numeric_series(df, "Touches in box per 90")
        out[name] = _safe_ratio(deep, box)
    else:
        out[name] = np.nan

    # 5. long_ball_target_share_of_receptions
    name = "long_ball_target_share_of_receptions"
    if has_cols("Received long passes per 90", "Received passes per 90"):
        rec_long = _numeric_series(df, "Received long passes per 90")
        rec = _numeric_series(df, "Received passes per 90")
        out[name] = _safe_ratio(rec_long, rec)
    else:
        out[name] = np.nan

    # 6. interception_share_of_defensive_actions
    name = "interception_share_of_defensive_actions"
    if has_cols("Interceptions per 90", "Successful defensive actions per 90"):
        inter = _numeric_series(df, "Interceptions per 90")
        succ_def = _numeric_series(df, "Successful defensive actions per 90")
        out[name] = _safe_ratio(inter, succ_def)
    else:
        out[name] = np.nan

    # 7. tier_relative_attacking_actions_zscore
    name = "tier_relative_attacking_actions_zscore"
    if has_cols("Successful attacking actions per 90", "tier"):
        att = _numeric_series(df, "Successful attacking actions per 90")
        out[name] = _tier_zscore(att, df["tier"])
    else:
        out[name] = np.nan

    # 8. tier_relative_penalty_area_pass_volume_quality
    name = "tier_relative_penalty_area_pass_volume_quality"
    if has_cols("Passes to penalty area per 90", "Accurate passes to penalty area, %", "tier"):
        vol = _numeric_series(df, "Passes to penalty area per 90")
        acc = _numeric_series(df, "Accurate passes to penalty area, %")
        completed = vol * acc / 100.0
        out[name] = _tier_zscore(completed, df["tier"])
    else:
        out[name] = np.nan

    # 9. fouls_drawn_per_duel
    name = "fouls_drawn_per_duel"
    if has_cols("Fouls suffered per 90", "Duels per 90"):
        fouls = _numeric_series(df, "Fouls suffered per 90")
        duels = _numeric_series(df, "Duels per 90")
        out[name] = _safe_ratio(fouls, duels)
    else:
        out[name] = np.nan

    # 10. chance_creation_breadth_share
    name = "chance_creation_breadth_share"
    if has_cols("Smart passes per 90", "Key passes per 90", "Shot assists per 90"):
        smart = _numeric_series(df, "Smart passes per 90")
        key = _numeric_series(df, "Key passes per 90")
        shot_ast = _numeric_series(df, "Shot assists per 90")
        total = smart + key + shot_ast
        out[name] = _safe_ratio(shot_ast, total)
    else:
        out[name] = np.nan

    return out