def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _group_zscore(values, groups):
    mean = values.groupby(groups).transform("mean")
    std = values.groupby(groups).transform("std")
    ok = values.notna() & mean.notna() & std.notna() & np.isfinite(std) & (std > 0)
    z = (values - mean) / std.where(ok)
    return z.where(ok)


def derive_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    age = _col(df, "age")
    tier = df["tier"] if "tier" in df.columns else pd.Series(np.nan, index=idx)

    out["age_z_within_tier"] = _group_zscore(age, tier) if "tier" in df.columns else np.nan
    out["age_squared_distance_from_peak"] = (age - 27) ** 2

    mv = _col(df, "mv_season_end_eur")
    minutes = _col(df, "minutes")
    mv_pos = mv.where(mv > 0)
    min_pos = minutes.where(minutes > 0)
    out["log_value_per_minute_played"] = np.log(mv_pos) - np.log(min_pos)

    pass_len = _col(df, "Average pass length, m")
    out["pass_length_z_within_tier"] = (
        _group_zscore(pass_len, tier) if "tier" in df.columns else np.nan
    )

    dribbles = _col(df, "Dribbles per 90")
    dribble_pct = _col(df, "Successful dribbles, %")
    out["successful_dribbles_per_90"] = dribbles * dribble_pct / 100

    prog = _col(df, "Progressive runs per 90")
    out["log1p_progressive_runs_per_90"] = np.log1p(prog.where(prog > -1))

    crosses = _col(df, "Crosses per 90")
    cross_pct = _col(df, "Accurate crosses, %")
    out["accurate_crosses_per_90"] = crosses * cross_pct / 100

    box_passes = _col(df, "Passes to penalty area per 90")
    box_pct = _col(df, "Accurate passes to penalty area, %")
    club_tier = _col(df, "club_tier")
    out["box_entry_passes_weighted_by_club_level"] = (
        box_passes * box_pct / 100 * ((5 - club_tier) / 4)
    )

    int90 = _col(df, "Interceptions per 90")
    padj = _col(df, "PAdj Interceptions")
    out["interception_context_ratio"] = int90 / padj.where(padj > 0)

    fouls_drawn = _col(df, "Fouls suffered per 90")
    fouls_comm = _col(df, "Fouls per 90")
    out["fouls_drawn_to_committed_ratio"] = fouls_drawn / fouls_comm.where(fouls_comm > 0)

    return out