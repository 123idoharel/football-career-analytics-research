def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _zscore_within_group(values, keys):
    grouped = values.groupby(keys)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    z = (values - mean) / std
    return z.where(std != 0)


def derive_features(df):
    specs = {
        "xA_per90_z_within_tier": ["tier", "xA per 90"],
        "mv_end_log_rel_tier_age_median": ["age", "tier", "mv_season_end_eur"],
        "goal_involvement_per90": ["Goals per 90", "Assists per 90"],
        "succ_attacking_actions_z_within_tier": ["tier", "Successful attacking actions per 90"],
        "xG_per_shot": ["Shots per 90", "xG per 90"],
        "availability_ratio": ["inj_days_out", "minutes"],
        "prog_passes_z_within_club_tier": ["club_tier", "Progressive passes per 90"],
        "shots_on_target_per90": ["tier", "Shots on target, %", "Shots per 90"],
    }

    out = pd.DataFrame(index=df.index)

    # 1. xA per 90 z-score within tier
    name = "xA_per90_z_within_tier"
    if _has_columns(df, specs[name]):
        x = _to_num(df, "xA per 90")
        out[name] = _zscore_within_group(x, df["tier"])
    else:
        out[name] = np.nan

    # 2. Log market value relative to tier-age median
    name = "mv_end_log_rel_tier_age_median"
    if _has_columns(df, specs[name]):
        mv = _to_num(df, "mv_season_end_eur")
        valid = mv > 0
        log_mv = pd.Series(np.nan, index=df.index, dtype="float64")
        log_mv[valid] = np.log(mv[valid])
        keys = [df["tier"], df["age"]]
        grp = log_mv.groupby(keys)
        grp_median = grp.transform("median")
        grp_count = grp.transform("count")
        rel = log_mv - grp_median
        out[name] = rel.where(grp_count >= 5)
    else:
        out[name] = np.nan

    # 3. Goal + assist per 90
    name = "goal_involvement_per90"
    if _has_columns(df, specs[name]):
        g = _to_num(df, "Goals per 90")
        a = _to_num(df, "Assists per 90")
        out[name] = g + a
    else:
        out[name] = np.nan

    # 4. Successful attacking actions z-score within tier
    name = "succ_attacking_actions_z_within_tier"
    if _has_columns(df, specs[name]):
        x = _to_num(df, "Successful attacking actions per 90")
        out[name] = _zscore_within_group(x, df["tier"])
    else:
        out[name] = np.nan

    # 5. xG per shot
    name = "xG_per_shot"
    if _has_columns(df, specs[name]):
        shots = _to_num(df, "Shots per 90")
        xg = _to_num(df, "xG per 90")
        shots = shots.where(shots != 0)
        out[name] = xg / shots
    else:
        out[name] = np.nan

    # 6. Availability ratio
    name = "availability_ratio"
    if _has_columns(df, specs[name]):
        inj = _to_num(df, "inj_days_out")
        out[name] = (1 - inj / 365).clip(0, 1)
    else:
        out[name] = np.nan

    # 7. Progressive passes z-score within club tier
    name = "prog_passes_z_within_club_tier"
    if _has_columns(df, specs[name]):
        x = _to_num(df, "Progressive passes per 90")
        out[name] = _zscore_within_group(x, df["club_tier"])
    else:
        out[name] = np.nan

    # 8. Shots on target per 90
    name = "shots_on_target_per90"
    if _has_columns(df, specs[name]):
        sot = _to_num(df, "Shots on target, %")
        shots = _to_num(df, "Shots per 90")
        out[name] = sot / 100 * shots
    else:
        out[name] = np.nan

    return out