def _get_series(df, name):
    if name not in df.columns:
        return None
    return df[name]


def _get_numeric(df, name):
    s = _get_series(df, name)
    if s is None:
        return None
    return pd.to_numeric(s, errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _group_zscore(values, keys):
    valid = values.notna() & keys.notna()
    grouped = values.groupby(keys)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    z = (values - mean) / std.where(std > 0)
    return z.where(valid)


def _group_gap(values, keys):
    valid = values.notna() & keys.notna()
    grouped = values.groupby(keys)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    gap = values - mean
    result = gap / std.where(std > 0)
    return result.where(valid)


def _group_percentile(values, keys):
    valid = values.notna() & keys.notna()
    pct = values.groupby(keys).rank(pct=True)
    return pct.where(valid)


def derive_features(df):
    out = {}

    # 1. xG_per90_tier_zscore
    tier = _get_series(df, "tier")
    xg = _get_numeric(df, "xG per 90")
    if tier is not None and xg is not None:
        out["xG_per90_tier_zscore"] = _group_zscore(xg, tier)
    else:
        out["xG_per90_tier_zscore"] = _nan_series(df)

    # 2. finishing_efficiency_tier_gap
    conv = _get_numeric(df, "Goal conversion, %")
    if tier is not None and conv is not None and _get_series(df, "Shots on target, %") is not None:
        out["finishing_efficiency_tier_gap"] = _group_gap(conv, tier)
    else:
        out["finishing_efficiency_tier_gap"] = _nan_series(df)

    # 3. key_pass_club_tier_zscore
    club_tier = _get_series(df, "club_tier")
    kp = _get_numeric(df, "Key passes per 90")
    if club_tier is not None and kp is not None:
        out["key_pass_club_tier_zscore"] = _group_zscore(kp, club_tier)
    else:
        out["key_pass_club_tier_zscore"] = _nan_series(df)

    # 4. progressive_run_tier_percentile
    pr = _get_numeric(df, "Progressive runs per 90")
    if tier is not None and pr is not None:
        out["progressive_run_tier_percentile"] = _group_percentile(pr, tier)
    else:
        out["progressive_run_tier_percentile"] = _nan_series(df)

    # 5. xG_per90_move_direction_zscore
    tier_d = _get_numeric(df, "tier_d")
    tier_num = _get_numeric(df, "tier")
    if tier_d is not None and tier_num is not None and xg is not None:
        move = tier_d - tier_num
        out["xG_per90_move_direction_zscore"] = _group_zscore(xg, move)
    else:
        out["xG_per90_move_direction_zscore"] = _nan_series(df)

    # 6. minutes_tier_zscore
    minutes = _get_numeric(df, "minutes")
    if tier is not None and minutes is not None:
        out["minutes_tier_zscore"] = _group_zscore(minutes, tier)
    else:
        out["minutes_tier_zscore"] = _nan_series(df)

    # 7. offensive_duel_club_tier_zscore
    duels = _get_numeric(df, "Offensive duels won, %")
    if club_tier is not None and duels is not None:
        out["offensive_duel_club_tier_zscore"] = _group_zscore(duels, club_tier)
    else:
        out["offensive_duel_club_tier_zscore"] = _nan_series(df)

    # 8. dribble_success_tier_zscore
    dribble_success = _get_numeric(df, "Successful dribbles, %")
    if tier is not None and dribble_success is not None and _get_series(df, "Dribbles per 90") is not None:
        out["dribble_success_tier_zscore"] = _group_zscore(dribble_success, tier)
    else:
        out["dribble_success_tier_zscore"] = _nan_series(df)

    # 9. xA_per90_club_tier_percentile
    xa = _get_numeric(df, "xA per 90")
    if club_tier is not None and xa is not None:
        out["xA_per90_club_tier_percentile"] = _group_percentile(xa, club_tier)
    else:
        out["xA_per90_club_tier_percentile"] = _nan_series(df)

    # 10. box_touch_tier_percentile
    box = _get_numeric(df, "Touches in box per 90")
    if tier is not None and box is not None:
        out["box_touch_tier_percentile"] = _group_percentile(box, tier)
    else:
        out["box_touch_tier_percentile"] = _nan_series(df)

    return pd.DataFrame(out, index=df.index)