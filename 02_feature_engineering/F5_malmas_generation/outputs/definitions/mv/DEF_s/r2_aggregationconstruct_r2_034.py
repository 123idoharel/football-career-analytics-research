def _get_numeric(df, name):
    if name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[name], errors="coerce").astype("float64")


def _group_zscore(values, groups):
    grp_mean = values.groupby(groups).transform("mean")
    grp_std = values.groupby(groups).transform("std")
    valid_std = np.isfinite(grp_std) & (grp_std > 0)
    valid = values.notna() & valid_std
    z = (values - grp_mean) / grp_std.where(valid_std)
    return z.where(valid)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    has_tier = "tier" in df.columns
    if has_tier:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index)

    age = _get_numeric(df, "age")
    if has_tier:
        out["age_z_within_tier"] = _group_zscore(age, tier)
    else:
        out["age_z_within_tier"] = pd.Series(np.nan, index=df.index, dtype="float64")
    out["age_squared_distance_from_peak"] = (age - 27) ** 2

    mv = _get_numeric(df, "mv_season_end_eur")
    minutes = _get_numeric(df, "minutes")
    mv_pos = mv.where(mv > 0)
    min_pos = minutes.where(minutes > 0)
    out["log_value_per_minute_played"] = np.log(mv_pos) - np.log(min_pos)

    pass_len = _get_numeric(df, "Average pass length, m")
    if has_tier:
        out["pass_length_z_within_tier"] = _group_zscore(pass_len, tier)
    else:
        out["pass_length_z_within_tier"] = pd.Series(np.nan, index=df.index, dtype="float64")

    dribbles = _get_numeric(df, "Dribbles per 90")
    dribble_pct = _get_numeric(df, "Successful dribbles, %")
    out["successful_dribbles_per_90"] = dribbles * dribble_pct / 100

    prog = _get_numeric(df, "Progressive runs per 90")
    out["log1p_progressive_runs_per_90"] = np.log1p(prog.where(prog > -1))

    crosses = _get_numeric(df, "Crosses per 90")
    cross_pct = _get_numeric(df, "Accurate crosses, %")
    out["accurate_crosses_per_90"] = crosses * cross_pct / 100

    box_passes = _get_numeric(df, "Passes to penalty area per 90")
    box_pct = _get_numeric(df, "Accurate passes to penalty area, %")
    club_tier = _get_numeric(df, "club_tier")
    out["box_entry_passes_weighted_by_club_level"] = (
        box_passes * box_pct / 100 * ((5 - club_tier) / 4)
    )

    int90 = _get_numeric(df, "Interceptions per 90")
    padj = _get_numeric(df, "PAdj Interceptions")
    out["interception_context_ratio"] = int90 / padj.where(padj > 0)

    fouls_drawn = _get_numeric(df, "Fouls suffered per 90")
    fouls_comm = _get_numeric(df, "Fouls per 90")
    out["fouls_drawn_to_committed_ratio"] = fouls_drawn / fouls_comm.where(fouls_comm > 0)

    return out