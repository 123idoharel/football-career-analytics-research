def _numeric_col(df, name):
    return pd.to_numeric(df[name], errors="coerce")


def _missing_columns(df, required):
    return [c for c in required if c not in df.columns]


def _safe_ratio(numerator, denominator):
    # Denominators that are zero or negative become NaN, so the division
    # yields NaN instead of inf and no warnings are raised.
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _goal_conversion_on_target_per_shot(df):
    req = ["Goals per 90", "Shots per 90", "Shots on target, %"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    goals = _numeric_col(df, "Goals per 90")
    shots = _numeric_col(df, "Shots per 90")
    pct = _numeric_col(df, "Shots on target, %")
    on_target = shots * pct / 100
    return _safe_ratio(goals, on_target)


def _hold_up_share_of_received_passes(df):
    req = ["Received passes per 90", "Received long passes per 90"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    received = _numeric_col(df, "Received passes per 90")
    long_received = _numeric_col(df, "Received long passes per 90")
    return _safe_ratio(long_received, received)


def _successful_smart_passes_per90(df):
    req = ["Smart passes per 90", "Accurate smart passes, %"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    volume = _numeric_col(df, "Smart passes per 90")
    pct = _numeric_col(df, "Accurate smart passes, %")
    return volume * pct / 100


def _accurate_crosses_per90(df):
    req = ["Crosses per 90", "Accurate crosses, %"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    volume = _numeric_col(df, "Crosses per 90")
    pct = _numeric_col(df, "Accurate crosses, %")
    return volume * pct / 100


def _successful_progressive_passes_per90(df):
    req = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    volume = _numeric_col(df, "Progressive passes per 90")
    pct = _numeric_col(df, "Accurate progressive passes, %")
    return volume * pct / 100


def _long_pass_share_of_passing(df):
    req = ["Passes per 90", "Long passes per 90"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    passes = _numeric_col(df, "Passes per 90")
    long_passes = _numeric_col(df, "Long passes per 90")
    return _safe_ratio(long_passes, passes)


def _defensive_duels_won_per90(df):
    req = ["Defensive duels per 90", "Defensive duels won, %"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    volume = _numeric_col(df, "Defensive duels per 90")
    pct = _numeric_col(df, "Defensive duels won, %")
    return volume * pct / 100


def _fouls_drawn_share(df):
    req = ["Fouls suffered per 90", "Fouls per 90"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    drawn = _numeric_col(df, "Fouls suffered per 90")
    committed = _numeric_col(df, "Fouls per 90")
    total = drawn + committed
    return _safe_ratio(drawn, total)


def _injury_longest_spell_share(df):
    req = ["inj_max_days", "inj_days_out"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    longest = _numeric_col(df, "inj_max_days")
    total = _numeric_col(df, "inj_days_out")
    return _safe_ratio(longest, total)


def _acceleration_tail_flag(df):
    req = ["Accelerations per 90"]
    if _missing_columns(df, req):
        return pd.Series(np.nan, index=df.index)
    accel = _numeric_col(df, "Accelerations per 90")
    flag = (accel >= 2.228).astype(float)
    return flag.where(accel.notna())


def derive_features(df):
    feature_builders = {
        "goal_conversion_on_target_per_shot": _goal_conversion_on_target_per_shot,
        "hold_up_share_of_received_passes": _hold_up_share_of_received_passes,
        "successful_smart_passes_per90": _successful_smart_passes_per90,
        "accurate_crosses_per90": _accurate_crosses_per90,
        "successful_progressive_passes_per90": _successful_progressive_passes_per90,
        "long_pass_share_of_passing": _long_pass_share_of_passing,
        "defensive_duels_won_per90": _defensive_duels_won_per90,
        "fouls_drawn_share": _fouls_drawn_share,
        "injury_longest_spell_share": _injury_longest_spell_share,
        "acceleration_tail_flag": _acceleration_tail_flag,
    }
    out = pd.DataFrame(index=df.index)
    for name, builder in feature_builders.items():
        out[name] = builder(df).astype(float)
    return out