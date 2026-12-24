def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _raw_column(df, name):
    if name in df.columns:
        return df[name]
    return pd.Series(np.nan, index=df.index, dtype="object")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _goal_overperformance_per90(df):
    goals = _numeric_column(df, "Goals per 90")
    xg = _numeric_column(df, "xG per 90")
    return goals - xg


def _xg_per_shot(df):
    xg = _numeric_column(df, "xG per 90")
    shots = _numeric_column(df, "Shots per 90")
    return _safe_divide(xg, shots)


def _successful_offensive_duels_per90(df):
    won_pct = _numeric_column(df, "Offensive duels won, %")
    duels = _numeric_column(df, "Offensive duels per 90")
    return won_pct / 100.0 * duels


def _xa_per_key_pass(df):
    xa = _numeric_column(df, "xA per 90")
    key_passes = _numeric_column(df, "Key passes per 90")
    return _safe_divide(xa, key_passes)


def _xg_per90_zscore_within_tier_clubtier(df):
    if "xG per 90" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    g = pd.DataFrame(
        {
            "tier": _raw_column(df, "tier"),
            "club_tier": _raw_column(df, "club_tier"),
            "xg": _numeric_column(df, "xG per 90"),
        },
        index=df.index,
    )
    grouped = g.groupby(["tier", "club_tier"], dropna=False)["xg"]
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    z = (g["xg"] - group_mean) / group_std.where(group_std > 0)
    return z.where(g["xg"].notna())


def _successful_dribbles_per90(df):
    dribbles = _numeric_column(df, "Dribbles per 90")
    success_pct = _numeric_column(df, "Successful dribbles, %")
    return dribbles * success_pct / 100.0


def _minutes_per_appearance_share(df):
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    return _safe_divide(minutes, matches * 90.0)


def _in_season_valuation_log_change(df):
    start = _numeric_column(df, "mv_season_start_eur")
    end = _numeric_column(df, "mv_season_end_eur")
    valid = (start > 0) & (end > 0)
    start_safe = start.where(valid)
    end_safe = end.where(valid)
    return np.log(end_safe) - np.log(start_safe)


def _progressive_actions_per90(df):
    passes = _numeric_column(df, "Progressive passes per 90")
    runs = _numeric_column(df, "Progressive runs per 90")
    return passes + runs


def _aerial_threat_share_of_goals(df):
    head_goals = _numeric_column(df, "Head goals per 90")
    goals = _numeric_column(df, "Goals per 90")
    return _safe_divide(head_goals, goals)


def derive_features(df):
    required = {
        "goal_overperformance_per90": ["Goals per 90", "xG per 90"],
        "xg_per_shot": ["xG per 90", "Shots per 90"],
        "successful_offensive_duels_per90": ["Offensive duels won, %", "Offensive duels per 90"],
        "xa_per_key_pass": ["xA per 90", "Key passes per 90"],
        "xg_per90_zscore_within_tier_clubtier": ["tier", "club_tier", "xG per 90"],
        "successful_dribbles_per90": ["Dribbles per 90", "Successful dribbles, %"],
        "minutes_per_appearance_share": ["minutes", "matches"],
        "in_season_valuation_log_change": ["mv_season_start_eur", "mv_season_end_eur"],
        "progressive_actions_per90": ["Progressive passes per 90", "Progressive runs per 90"],
        "aerial_threat_share_of_goals": ["Head goals per 90", "Goals per 90"],
    }

    builders = {
        "goal_overperformance_per90": _goal_overperformance_per90,
        "xg_per_shot": _xg_per_shot,
        "successful_offensive_duels_per90": _successful_offensive_duels_per90,
        "xa_per_key_pass": _xa_per_key_pass,
        "xg_per90_zscore_within_tier_clubtier": _xg_per90_zscore_within_tier_clubtier,
        "successful_dribbles_per90": _successful_dribbles_per90,
        "minutes_per_appearance_share": _minutes_per_appearance_share,
        "in_season_valuation_log_change": _in_season_valuation_log_change,
        "progressive_actions_per90": _progressive_actions_per90,
        "aerial_threat_share_of_goals": _aerial_threat_share_of_goals,
    }

    out = pd.DataFrame(index=df.index)
    for name, cols in required.items():
        if all(c in df.columns for c in cols):
            out[name] = builders[name](df).astype("float64")
        else:
            out[name] = pd.Series(np.nan, index=df.index, dtype="float64")
    return out