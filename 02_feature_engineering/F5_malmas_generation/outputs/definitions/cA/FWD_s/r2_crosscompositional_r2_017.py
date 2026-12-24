def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _has_required_columns(df, cols):
    return all(col in df.columns for col in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    result = numerator / denominator
    return result.replace([np.inf, -np.inf], np.nan)


def _goals_minus_xg_per_90(df):
    base = ["Goals per 90", "xG per 90"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    goals = _numeric_column(df, "Goals per 90")
    xg = _numeric_column(df, "xG per 90")
    return goals - xg


def _accurate_crosses_per_90(df):
    base = ["Crosses per 90", "Accurate crosses, %"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    crosses = _numeric_column(df, "Crosses per 90")
    accuracy = _numeric_column(df, "Accurate crosses, %")
    return crosses * accuracy / 100.0


def _successful_progressive_passes_per_90(df):
    base = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    passes = _numeric_column(df, "Progressive passes per 90")
    accuracy = _numeric_column(df, "Accurate progressive passes, %")
    return passes * accuracy / 100.0


def _successful_through_passes_per_90(df):
    base = ["Through passes per 90", "Accurate through passes, %"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    passes = _numeric_column(df, "Through passes per 90")
    accuracy = _numeric_column(df, "Accurate through passes, %")
    return passes * accuracy / 100.0


def _successful_smart_passes_per_90(df):
    base = ["Smart passes per 90", "Accurate smart passes, %"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    passes = _numeric_column(df, "Smart passes per 90")
    accuracy = _numeric_column(df, "Accurate smart passes, %")
    return passes * accuracy / 100.0


def _fouls_drawn_to_committed_ratio(df):
    base = ["Fouls suffered per 90", "Fouls per 90"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    drawn = _numeric_column(df, "Fouls suffered per 90")
    committed = _numeric_column(df, "Fouls per 90")
    return _safe_ratio(drawn, committed)


def _box_touch_to_box_pass_ratio(df):
    base = [
        "Accurate passes to penalty area, %",
        "Passes to penalty area per 90",
        "Touches in box per 90",
    ]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    touches = _numeric_column(df, "Touches in box per 90")
    box_passes = _numeric_column(df, "Passes to penalty area per 90")
    return _safe_ratio(touches, box_passes)


def _aerial_wins_per_crossing_success(df):
    base = ["Aerial duels per 90", "Aerial duels won, %", "Accurate crosses, %"]
    if not _has_required_columns(df, base):
        return _nan_series(df)
    aerial_duels = _numeric_column(df, "Aerial duels per 90")
    aerial_won_pct = _numeric_column(df, "Aerial duels won, %")
    cross_acc_pct = _numeric_column(df, "Accurate crosses, %")
    aerial_wins = aerial_duels * aerial_won_pct / 100.0
    cross_success_share = cross_acc_pct / 100.0
    return _safe_ratio(aerial_wins, cross_success_share)


def derive_features(df):
    feature_builders = {
        "goals_minus_xg_per_90": _goals_minus_xg_per_90,
        "accurate_crosses_per_90": _accurate_crosses_per_90,
        "successful_progressive_passes_per_90": _successful_progressive_passes_per_90,
        "successful_through_passes_per_90": _successful_through_passes_per_90,
        "successful_smart_passes_per_90": _successful_smart_passes_per_90,
        "fouls_drawn_to_committed_ratio": _fouls_drawn_to_committed_ratio,
        "box_touch_to_box_pass_ratio": _box_touch_to_box_pass_ratio,
        "aerial_wins_per_crossing_success": _aerial_wins_per_crossing_success,
    }
    result = {}
    for name, builder in feature_builders.items():
        result[name] = builder(df)
    return pd.DataFrame(result, index=df.index)