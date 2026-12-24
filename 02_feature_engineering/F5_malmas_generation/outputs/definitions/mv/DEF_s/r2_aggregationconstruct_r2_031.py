def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _zscore_within_group(values, group_keys):
    group_mean = values.groupby(group_keys).transform("mean")
    group_std = values.groupby(group_keys).transform("std")
    valid = (
        values.notna()
        & group_mean.notna()
        & group_std.notna()
        & np.isfinite(group_std)
        & (group_std > 0)
    )
    result = (values - group_mean) / group_std.where(valid)
    return result.where(valid)


def derive_features(df):
    index = df.index
    out = {}

    # age_z_within_tier
    if _all_present(df, ["tier", "age"]):
        age = _numeric_column(df, "age")
        out["age_z_within_tier"] = _zscore_within_group(age, df["tier"])
    else:
        out["age_z_within_tier"] = pd.Series(np.nan, index=index)

    # age_squared_distance_from_peak
    if "age" in df.columns:
        age = _numeric_column(df, "age")
        out["age_squared_distance_from_peak"] = (age - 27) ** 2
    else:
        out["age_squared_distance_from_peak"] = pd.Series(np.nan, index=index)

    # log_value_per_minute_played
    if _all_present(df, ["mv_season_end_eur", "minutes"]):
        mv = _numeric_column(df, "mv_season_end_eur")
        mins = _numeric_column(df, "minutes")
        mv_pos = mv.where(mv > 0)
        mins_pos = mins.where(mins > 0)
        out["log_value_per_minute_played"] = np.log(mv_pos) - np.log(mins_pos)
    else:
        out["log_value_per_minute_played"] = pd.Series(np.nan, index=index)

    # pass_length_z_within_tier
    pl_col = "Average pass length, m"
    if _all_present(df, ["tier", pl_col]):
        pl = _numeric_column(df, pl_col)
        out["pass_length_z_within_tier"] = _zscore_within_group(pl, df["tier"])
    else:
        out["pass_length_z_within_tier"] = pd.Series(np.nan, index=index)

    # successful_dribbles_per_90
    if _all_present(df, ["Dribbles per 90", "Successful dribbles, %"]):
        d90 = _numeric_column(df, "Dribbles per 90")
        dpct = _numeric_column(df, "Successful dribbles, %")
        out["successful_dribbles_per_90"] = d90 * dpct / 100
    else:
        out["successful_dribbles_per_90"] = pd.Series(np.nan, index=index)

    # log1p_progressive_runs_per_90
    if "Progressive runs per 90" in df.columns:
        pr = _numeric_column(df, "Progressive runs per 90")
        out["log1p_progressive_runs_per_90"] = np.log1p(pr.where(pr > -1))
    else:
        out["log1p_progressive_runs_per_90"] = pd.Series(np.nan, index=index)

    # accurate_crosses_per_90
    if _all_present(df, ["Crosses per 90", "Accurate crosses, %"]):
        c90 = _numeric_column(df, "Crosses per 90")
        cpct = _numeric_column(df, "Accurate crosses, %")
        out["accurate_crosses_per_90"] = c90 * cpct / 100
    else:
        out["accurate_crosses_per_90"] = pd.Series(np.nan, index=index)

    # box_entry_passes_weighted_by_club_level
    box_cols = [
        "Passes to penalty area per 90",
        "Accurate passes to penalty area, %",
        "club_tier",
    ]
    if _all_present(df, box_cols):
        bp = _numeric_column(df, "Passes to penalty area per 90")
        bpct = _numeric_column(df, "Accurate passes to penalty area, %")
        ct = _numeric_column(df, "club_tier")
        out["box_entry_passes_weighted_by_club_level"] = (
            bp * bpct / 100 * ((5 - ct) / 4)
        )
    else:
        out["box_entry_passes_weighted_by_club_level"] = pd.Series(np.nan, index=index)

    # interception_context_ratio
    if _all_present(df, ["Interceptions per 90", "PAdj Interceptions"]):
        ic = _numeric_column(df, "Interceptions per 90")
        padj = _numeric_column(df, "PAdj Interceptions")
        out["interception_context_ratio"] = ic / padj.where(padj > 0)
    else:
        out["interception_context_ratio"] = pd.Series(np.nan, index=index)

    # fouls_drawn_to_committed_ratio
    if _all_present(df, ["Fouls suffered per 90", "Fouls per 90"]):
        fs = _numeric_column(df, "Fouls suffered per 90")
        fc = _numeric_column(df, "Fouls per 90")
        out["fouls_drawn_to_committed_ratio"] = fs / fc.where(fc > 0)
    else:
        out["fouls_drawn_to_committed_ratio"] = pd.Series(np.nan, index=index)

    result = pd.DataFrame(
        {k: pd.Series(v, index=index) for k, v in out.items()},
        index=index,
    )
    return result