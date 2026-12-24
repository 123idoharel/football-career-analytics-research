def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _missing_feature(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _finishing_overperformance_vs_xg(df):
    name = "finishing_overperformance_vs_xg"
    if not _has_columns(df, ["Goals per 90", "xG per 90"]):
        return _missing_feature(df, name)
    goals = _numeric_column(df, "Goals per 90")
    xg = _numeric_column(df, "xG per 90")
    return (goals - xg).rename(name)


def _assist_overperformance_vs_xa(df):
    name = "assist_overperformance_vs_xa"
    if not _has_columns(df, ["Assists per 90", "xA per 90"]):
        return _missing_feature(df, name)
    assists = _numeric_column(df, "Assists per 90")
    xa = _numeric_column(df, "xA per 90")
    return (assists - xa).rename(name)


def _average_shot_quality_xg_per_shot(df):
    name = "average_shot_quality_xg_per_shot"
    if not _has_columns(df, ["xG per 90", "Shots per 90"]):
        return _missing_feature(df, name)
    xg = _numeric_column(df, "xG per 90")
    shots = _numeric_column(df, "Shots per 90")
    shots_pos = shots.where(shots > 0)
    return (xg / shots_pos).rename(name)


def _smart_pass_inactive_flag(df):
    name = "smart_pass_inactive_flag"
    if not _has_columns(df, ["Smart passes per 90"]):
        return _missing_feature(df, name)
    sp = _numeric_column(df, "Smart passes per 90")
    return (sp == 0).astype(float).where(sp.notna()).rename(name)


def _designated_penalty_taker_flag(df):
    name = "designated_penalty_taker_flag"
    if not _has_columns(df, ["Penalties taken"]):
        return _missing_feature(df, name)
    pt = _numeric_column(df, "Penalties taken")
    return (pt > 0).astype(float).where(pt.notna()).rename(name)


def _head_goal_share_of_goals(df):
    name = "head_goal_share_of_goals"
    if not _has_columns(df, ["Head goals per 90", "Goals per 90"]):
        return _missing_feature(df, name)
    head = _numeric_column(df, "Head goals per 90")
    goals = _numeric_column(df, "Goals per 90")
    goals_pos = goals.where(goals > 0)
    return (head / goals_pos).rename(name)


def _wide_delivery_side_imbalance(df):
    name = "wide_delivery_side_imbalance"
    if not _has_columns(df, ["Crosses from left flank per 90", "Crosses from right flank per 90"]):
        return _missing_feature(df, name)
    left = _numeric_column(df, "Crosses from left flank per 90")
    right = _numeric_column(df, "Crosses from right flank per 90")
    total = left + right
    total_pos = total.where(total > 0)
    return ((left - right).abs() / total_pos).rename(name)


def _high_volume_dribble_success(df):
    name = "high_volume_dribble_success"
    if not _has_columns(df, ["Dribbles per 90", "Successful dribbles, %"]):
        return _missing_feature(df, name)
    dribbles = _numeric_column(df, "Dribbles per 90")
    success = _numeric_column(df, "Successful dribbles, %")
    mask = dribbles >= 5.6
    return success.where(mask).rename(name)


def _season_start_valuation_missing_flag(df):
    name = "season_start_valuation_missing_flag"
    if not _has_columns(df, ["mv_season_start_eur"]):
        return _missing_feature(df, name)
    return df["mv_season_start_eur"].isna().astype(float).rename(name)


def derive_features(df):
    builders = [
        _finishing_overperformance_vs_xg,
        _assist_overperformance_vs_xa,
        _average_shot_quality_xg_per_shot,
        _smart_pass_inactive_flag,
        _designated_penalty_taker_flag,
        _head_goal_share_of_goals,
        _wide_delivery_side_imbalance,
        _high_volume_dribble_success,
        _season_start_valuation_missing_flag,
    ]
    columns = [builder(df) for builder in builders]
    result = pd.concat(columns, axis=1)
    result.index = df.index
    return result