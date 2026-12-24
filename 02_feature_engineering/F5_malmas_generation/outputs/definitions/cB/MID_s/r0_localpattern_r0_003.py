def _get_numeric_column(df, column_name):
    if column_name not in df.columns:
        return None
    return pd.to_numeric(df[column_name], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom = denominator.replace(0, np.nan)
    return numerator / denom


def _derive_finishing_over_xg_p90(df):
    goals = _get_numeric_column(df, "Goals per 90")
    xg = _get_numeric_column(df, "xG per 90")
    if goals is None or xg is None:
        return _nan_series(df)
    return goals - xg


def _derive_flank_specialisation_index(df):
    left = _get_numeric_column(df, "Crosses from left flank per 90")
    right = _get_numeric_column(df, "Crosses from right flank per 90")
    if left is None or right is None:
        return _nan_series(df)
    denom = (left + right).replace(0, np.nan)
    return (left - right) / denom


def _derive_box_arrival_shot_conversion(df):
    shots = _get_numeric_column(df, "Shots per 90")
    box_touches = _get_numeric_column(df, "Touches in box per 90")
    if shots is None or box_touches is None:
        return _nan_series(df)
    return _safe_divide(shots, box_touches)


def _derive_minutes_per_appearance(df):
    minutes = _get_numeric_column(df, "minutes")
    matches = _get_numeric_column(df, "matches")
    if minutes is None or matches is None:
        return _nan_series(df)
    return _safe_divide(minutes, matches)


def _derive_progressive_pass_elite_tail_flag(df):
    prog = _get_numeric_column(df, "Progressive passes per 90")
    if prog is None:
        return _nan_series(df)
    non_null = prog.dropna()
    if non_null.empty:
        return _nan_series(df)
    threshold = non_null.quantile(0.95)
    flag = (prog >= threshold).astype("float64")
    flag[prog.isna()] = np.nan
    return flag


def _derive_vertical_pass_directness_share(df):
    vertical = _get_numeric_column(df, "Vertical passes per 90")
    passes = _get_numeric_column(df, "Passes per 90")
    if vertical is None or passes is None:
        return _nan_series(df)
    return _safe_divide(vertical, passes)


def _derive_carry_to_dribble_progression_ratio(df):
    prog_runs = _get_numeric_column(df, "Progressive runs per 90")
    dribbles = _get_numeric_column(df, "Dribbles per 90")
    if prog_runs is None or dribbles is None:
        return _nan_series(df)
    return _safe_divide(prog_runs, dribbles)


def _derive_aerial_finisher_flag(df):
    head_goals = _get_numeric_column(df, "Head goals per 90")
    if head_goals is None:
        return _nan_series(df)
    flag = (head_goals > 0).astype("float64")
    flag[head_goals.isna()] = np.nan
    return flag


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result["finishing_over_xg_p90"] = _derive_finishing_over_xg_p90(df)
    result["flank_specialisation_index"] = _derive_flank_specialisation_index(df)
    result["box_arrival_shot_conversion"] = _derive_box_arrival_shot_conversion(df)
    result["minutes_per_appearance"] = _derive_minutes_per_appearance(df)
    result["progressive_pass_elite_tail_flag"] = _derive_progressive_pass_elite_tail_flag(df)
    result["vertical_pass_directness_share"] = _derive_vertical_pass_directness_share(df)
    result["carry_to_dribble_progression_ratio"] = _derive_carry_to_dribble_progression_ratio(df)
    result["aerial_finisher_flag"] = _derive_aerial_finisher_flag(df)
    return result