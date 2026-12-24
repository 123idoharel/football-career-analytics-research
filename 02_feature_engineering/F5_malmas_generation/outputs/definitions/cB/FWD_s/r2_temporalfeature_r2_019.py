def _numeric_col(df, name):
    return pd.to_numeric(df[name], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _log_mv_end_per_goal_involvement(df):
    cols = ["mv_end_eur", "xG per 90", "xA per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mv = _numeric_col(df, "mv_end_eur")
    involvement = _numeric_col(df, "xG per 90") + _numeric_col(df, "xA per 90")
    mask = (mv > 0) & (involvement > 0)
    return np.log(mv.where(mask)) - np.log(involvement.where(mask))


def _progressive_carry_share(df):
    cols = ["Progressive passes per 90", "Progressive runs per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    passes = _numeric_col(df, "Progressive passes per 90")
    runs = _numeric_col(df, "Progressive runs per 90")
    total = passes + runs
    return runs / total.where(total > 0)


def _injury_days_per_1000_minutes(df):
    cols = ["inj_days_out", "minutes"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    inj = _numeric_col(df, "inj_days_out")
    minutes = _numeric_col(df, "minutes")
    return inj / (minutes.where(minutes > 0) / 1000)


def _defensive_duels_won_per90(df):
    cols = ["Defensive duels per 90", "Defensive duels won, %"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    volume = _numeric_col(df, "Defensive duels per 90")
    win_pct = _numeric_col(df, "Defensive duels won, %")
    return volume * win_pct / 100


def _draw_to_commit_foul_ratio(df):
    cols = ["Fouls suffered per 90", "Fouls per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    suffered = _numeric_col(df, "Fouls suffered per 90")
    committed = _numeric_col(df, "Fouls per 90")
    return suffered / committed.where(committed > 0)


def _goals_per_shot_on_target(df):
    cols = ["Goals per 90", "Shots per 90", "Shots on target, %"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    goals = _numeric_col(df, "Goals per 90")
    shots = _numeric_col(df, "Shots per 90")
    sot_pct = _numeric_col(df, "Shots on target, %")
    shots_on_target = shots * sot_pct / 100
    return goals / shots_on_target.where(shots_on_target > 0)


def _minutes_z_within_tier(df):
    cols = ["minutes", "tier"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    minutes = _numeric_col(df, "minutes")
    tier = df["tier"]
    grp = minutes.groupby(tier)
    grp_mean = grp.transform("mean")
    grp_std = grp.transform("std")
    z = (minutes - grp_mean) / grp_std.where(grp_std > 0)
    return z


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["log_mv_end_per_goal_involvement"] = _log_mv_end_per_goal_involvement(df)
    out["progressive_carry_share"] = _progressive_carry_share(df)
    out["injury_days_per_1000_minutes"] = _injury_days_per_1000_minutes(df)
    out["defensive_duels_won_per90"] = _defensive_duels_won_per90(df)
    out["draw_to_commit_foul_ratio"] = _draw_to_commit_foul_ratio(df)
    out["goals_per_shot_on_target"] = _goals_per_shot_on_target(df)
    out["minutes_z_within_tier"] = _minutes_z_within_tier(df)
    return out