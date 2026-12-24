def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _check_columns(df, required):
    return all(col in df.columns for col in required)


def _derive_deep_completions_per_box_touch(df):
    required = ["Touches in box per 90", "Deep completions per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    touches = _numeric_column(df, "Touches in box per 90")
    deep = _numeric_column(df, "Deep completions per 90")
    return _safe_ratio(deep, touches).rename("deep_completions_per_box_touch")


def _derive_successful_defensive_duels_per90(df):
    required = ["Defensive duels per 90", "Defensive duels won, %"]
    if not _check_columns(df, required):
        return _nan_series(df)
    duels = _numeric_column(df, "Defensive duels per 90")
    won_pct = _numeric_column(df, "Defensive duels won, %")
    return (duels * won_pct / 100.0).rename("successful_defensive_duels_per90")


def _derive_forward_pass_directness(df):
    required = ["Forward passes per 90", "Passes per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    fwd = _numeric_column(df, "Forward passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    return _safe_ratio(fwd, passes).rename("forward_pass_directness")


def _derive_six_yard_cross_share(df):
    required = ["Crosses to goalie box per 90", "Crosses per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    goalie_box = _numeric_column(df, "Crosses to goalie box per 90")
    crosses = _numeric_column(df, "Crosses per 90")
    return _safe_ratio(goalie_box, crosses).rename("six_yard_cross_share")


def _derive_head_goal_share(df):
    required = ["Head goals per 90", "Goals per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    head = _numeric_column(df, "Head goals per 90")
    goals = _numeric_column(df, "Goals per 90")
    return _safe_ratio(head, goals).rename("head_goal_share")


def _derive_completed_passes_per90(df):
    required = ["Passes per 90", "Accurate passes, %"]
    if not _check_columns(df, required):
        return _nan_series(df)
    passes = _numeric_column(df, "Passes per 90")
    accuracy = _numeric_column(df, "Accurate passes, %")
    return (passes * accuracy / 100.0).rename("completed_passes_per90")


def _derive_long_ball_target_share(df):
    required = ["Received long passes per 90", "Received passes per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    long_recv = _numeric_column(df, "Received long passes per 90")
    recv = _numeric_column(df, "Received passes per 90")
    return _safe_ratio(long_recv, recv).rename("long_ball_target_share")


def _derive_fouls_drawn_share(df):
    required = ["Fouls suffered per 90", "Fouls per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    suffered = _numeric_column(df, "Fouls suffered per 90")
    committed = _numeric_column(df, "Fouls per 90")
    total = suffered + committed
    return _safe_ratio(suffered, total).rename("fouls_drawn_share")


def _derive_penalty_taker_flag(df):
    required = ["Penalties taken"]
    if not _check_columns(df, required):
        return _nan_series(df)
    pens = _numeric_column(df, "Penalties taken")
    flag = (pens >= 1).astype("float64")
    flag = flag.where(pens.notna())
    return flag.rename("penalty_taker_flag")


def _derive_acceleration_to_progressive_run_ratio(df):
    required = ["Accelerations per 90", "Progressive runs per 90"]
    if not _check_columns(df, required):
        return _nan_series(df)
    accel = _numeric_column(df, "Accelerations per 90")
    prog = _numeric_column(df, "Progressive runs per 90")
    return _safe_ratio(accel, prog).rename("acceleration_to_progressive_run_ratio")


def derive_features(df):
    parts = [
        _derive_deep_completions_per_box_touch(df),
        _derive_successful_defensive_duels_per90(df),
        _derive_forward_pass_directness(df),
        _derive_six_yard_cross_share(df),
        _derive_head_goal_share(df),
        _derive_completed_passes_per90(df),
        _derive_long_ball_target_share(df),
        _derive_fouls_drawn_share(df),
        _derive_penalty_taker_flag(df),
        _derive_acceleration_to_progressive_run_ratio(df),
    ]
    result = pd.concat(parts, axis=1)
    result.index = df.index
    return result