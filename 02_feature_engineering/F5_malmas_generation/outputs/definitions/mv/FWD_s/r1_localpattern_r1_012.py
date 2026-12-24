def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _high_volume_goal_conversion(df):
    req = ["Goal conversion, %", "Shots per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    conv = _get_numeric(df, "Goal conversion, %")
    shots = _get_numeric(df, "Shots per 90")
    gate = shots >= 2.34
    return conv.where(gate)


def _attacking_duel_share(df):
    req = ["Offensive duels per 90", "Defensive duels per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    offensive = _get_numeric(df, "Offensive duels per 90")
    defensive = _get_numeric(df, "Defensive duels per 90")
    total = offensive + defensive
    return offensive / total.where(total > 0)


def _progressive_carry_share(df):
    req = ["Progressive runs per 90", "Progressive passes per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    runs = _get_numeric(df, "Progressive runs per 90")
    passes = _get_numeric(df, "Progressive passes per 90")
    total = runs + passes
    return runs / total.where(total > 0)


def _flank_accuracy_gap_gated(df):
    req = [
        "Accurate crosses from left flank, %",
        "Accurate crosses from right flank, %",
        "Crosses from left flank per 90",
        "Crosses from right flank per 90",
    ]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    acc_l = _get_numeric(df, "Accurate crosses from left flank, %")
    acc_r = _get_numeric(df, "Accurate crosses from right flank, %")
    vol_l = _get_numeric(df, "Crosses from left flank per 90")
    vol_r = _get_numeric(df, "Crosses from right flank per 90")
    gate = (vol_l >= 0.5) & (vol_r >= 0.5)
    return (acc_l - acc_r).where(gate)


def _box_touch_to_shot_ratio(df):
    req = ["Shots per 90", "Touches in box per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    shots = _get_numeric(df, "Shots per 90")
    touches = _get_numeric(df, "Touches in box per 90")
    return shots / touches.where(touches > 0)


def _through_pass_accuracy_gated(df):
    req = ["Accurate through passes, %", "Through passes per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    acc = _get_numeric(df, "Accurate through passes, %")
    vol = _get_numeric(df, "Through passes per 90")
    return acc.where(vol >= 0.78)


def _long_ball_target_share(df):
    req = ["Received long passes per 90", "Received passes per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    long_r = _get_numeric(df, "Received long passes per 90")
    recv = _get_numeric(df, "Received passes per 90")
    return long_r / recv.where(recv > 0)


def _goal_conversion_z_within_tier(df):
    req = ["Goal conversion, %"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    conv = _get_numeric(df, "Goal conversion, %")
    if "tier" in df.columns:
        keys = df["tier"]
        grp_mean = conv.groupby(keys).transform("mean")
        grp_std = conv.groupby(keys).transform("std")
    else:
        grp_mean = pd.Series(conv.mean(), index=df.index, dtype="float64")
        grp_std = pd.Series(conv.std(), index=df.index, dtype="float64")
    grp_std = grp_std.where(grp_std != 0)
    return (conv - grp_mean) / grp_std


def _shots_on_target_gated(df):
    req = ["Shots on target, %", "Shots per 90"]
    if not _has_columns(df, req):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    sot = _get_numeric(df, "Shots on target, %")
    shots = _get_numeric(df, "Shots per 90")
    return sot.where(shots >= 1.82)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["high_volume_goal_conversion"] = _high_volume_goal_conversion(df)
    out["attacking_duel_share"] = _attacking_duel_share(df)
    out["progressive_carry_share"] = _progressive_carry_share(df)
    out["flank_accuracy_gap_gated"] = _flank_accuracy_gap_gated(df)
    out["box_touch_to_shot_ratio"] = _box_touch_to_shot_ratio(df)
    out["through_pass_accuracy_gated"] = _through_pass_accuracy_gated(df)
    out["long_ball_target_share"] = _long_ball_target_share(df)
    out["goal_conversion_z_within_tier"] = _goal_conversion_z_within_tier(df)
    out["shots_on_target_gated"] = _shots_on_target_gated(df)
    return out