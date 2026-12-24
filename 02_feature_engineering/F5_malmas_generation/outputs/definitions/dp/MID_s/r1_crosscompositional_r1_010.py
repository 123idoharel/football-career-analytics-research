def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    guarded_denominator = denominator.where(denominator > 0)
    return numerator / guarded_denominator


def _percentile_rank_within_group(values, groups):
    n = len(values)
    result = np.full(n, np.nan, dtype="float64")
    valid = values.notna() & groups.notna()
    if not valid.any():
        return result
    sub = pd.DataFrame(
        {"v": values.to_numpy(), "g": groups.to_numpy()},
        index=np.arange(n),
    )
    ranks = sub.loc[valid.to_numpy()].groupby("g")["v"].rank(pct=True)
    result[ranks.index.to_numpy()] = ranks.to_numpy()
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    prog_passes = _numeric_column(df, "Progressive passes per 90")
    prog_acc = _numeric_column(df, "Accurate progressive passes, %")
    long_passes = _numeric_column(df, "Long passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    avg_long_len = _numeric_column(df, "Average long pass length, m")
    avg_len = _numeric_column(df, "Average pass length, m")
    xg = _numeric_column(df, "xG per 90")
    shots = _numeric_column(df, "Shots per 90")
    goals = _numeric_column(df, "Goals per 90")
    box_touches = _numeric_column(df, "Touches in box per 90")
    interceptions = _numeric_column(df, "Interceptions per 90")
    successful_def = _numeric_column(df, "Successful defensive actions per 90")
    crosses = _numeric_column(df, "Crosses per 90")
    acc_crosses = _numeric_column(df, "Accurate crosses, %")
    def_duels = _numeric_column(df, "Defensive duels per 90")
    def_duels_won = _numeric_column(df, "Defensive duels won, %")
    fouls = _numeric_column(df, "Fouls per 90")

    if "tier" in df.columns:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index, dtype="object")

    out["progressive_passes_pct_within_tier"] = _percentile_rank_within_group(
        prog_passes, tier
    )

    out["effective_progressive_volume"] = prog_passes * (prog_acc / 100.0)

    out["long_pass_share_of_passing"] = _safe_ratio(long_passes, passes)

    out["long_vs_overall_pass_length_gap"] = avg_long_len - avg_len

    out["average_shot_quality"] = _safe_ratio(xg, shots)

    out["box_touch_goal_conversion"] = _safe_ratio(goals, box_touches)

    out["interception_share_of_defensive_actions"] = _safe_ratio(
        interceptions, successful_def
    )

    out["accurate_crosses_per_90"] = crosses * (acc_crosses / 100.0)

    out["defensive_duels_won_per_90"] = def_duels * (def_duels_won / 100.0)

    out["fouls_per_defensive_duel"] = _safe_ratio(fouls, def_duels)

    return out