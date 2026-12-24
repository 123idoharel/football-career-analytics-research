def _numeric_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_share(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _group_zscore(values, groups):
    grouped_mean = values.groupby(groups).transform("mean")
    grouped_std = values.groupby(groups).transform("std")
    grouped_std = grouped_std.where(grouped_std > 0)
    return (values - grouped_mean) / grouped_std


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    interceptions = _numeric_col(df, "Interceptions per 90")
    def_actions = _numeric_col(df, "Successful defensive actions per 90")
    out["interception_share_of_defensive_actions"] = _safe_share(interceptions, def_actions)

    prog_runs = _numeric_col(df, "Progressive runs per 90")
    prog_passes = _numeric_col(df, "Progressive passes per 90")
    total_prog = prog_runs + prog_passes
    out["carry_share_of_progression"] = _safe_share(prog_runs, total_prog)

    pen_passes = _numeric_col(df, "Passes to penalty area per 90")
    pen_acc = _numeric_col(df, "Accurate passes to penalty area, %")
    out["accurate_penalty_area_passes_per_90"] = pen_passes * pen_acc / 100

    if "tier" in df.columns:
        tier = df["tier"]
        out["def_actions_z_within_tier"] = _group_zscore(def_actions, tier)
    else:
        out["def_actions_z_within_tier"] = pd.Series(np.nan, index=df.index, dtype="float64")

    crosses = _numeric_col(df, "Crosses per 90")
    cross_acc = _numeric_col(df, "Accurate crosses, %")
    out["accurate_crosses_per_90"] = crosses * cross_acc / 100

    dribbles = _numeric_col(df, "Dribbles per 90")
    dribble_succ = _numeric_col(df, "Successful dribbles, %")
    out["successful_dribbles_per_90"] = dribbles * dribble_succ / 100

    passes = _numeric_col(df, "Passes per 90")
    pass_acc = _numeric_col(df, "Accurate passes, %")
    out["completed_passes_per_90"] = passes * pass_acc / 100

    if "club_tier" in df.columns:
        club_tier = _numeric_col(df, "club_tier")
        out["progressive_passes_weighted_by_club_tier"] = prog_passes * ((5 - club_tier) / 4)
    else:
        out["progressive_passes_weighted_by_club_tier"] = pd.Series(
            np.nan, index=df.index, dtype="float64"
        )

    sliding = _numeric_col(df, "Sliding tackles per 90")
    duels = _numeric_col(df, "Defensive duels per 90")
    out["sliding_tackle_share_of_defensive_duels"] = _safe_share(sliding, duels)

    inj = _numeric_col(df, "inj_count")
    flag = (inj >= 2).astype("float64").where(inj.notna())
    out["recurrent_injury_flag"] = flag.astype("Int64")

    return out