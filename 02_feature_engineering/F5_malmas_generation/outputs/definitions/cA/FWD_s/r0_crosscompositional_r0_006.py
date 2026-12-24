def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _goal_overperformance_ratio(df):
    if not _has_columns(df, ["Goals per 90", "xG per 90"]):
        return _nan_series(df)
    goals = _get_numeric(df, "Goals per 90")
    xg = _get_numeric(df, "xG per 90")
    xg_safe = xg.where(xg > 0)
    return goals / xg_safe


def _xg_z_within_competitive_level(df):
    if not _has_columns(df, ["xG per 90", "tier", "club_tier"]):
        return _nan_series(df)
    xg = _get_numeric(df, "xG per 90")
    keys = [df["tier"], df["club_tier"]]
    grouped = xg.groupby(keys)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    group_std_safe = group_std.where(group_std > 0)
    return (xg - group_mean) / group_std_safe


def _log_value_per_expected_contribution(df):
    if not _has_columns(df, ["mv_start_eur", "xG per 90", "xA per 90"]):
        return _nan_series(df)
    mv = _get_numeric(df, "mv_start_eur")
    xg = _get_numeric(df, "xG per 90")
    xa = _get_numeric(df, "xA per 90")
    mv_safe = mv.where(mv > 0)
    contrib = xg + xa
    contrib_safe = contrib.where(contrib > 0)
    return pd.Series(
        np.log10(mv_safe) - np.log10(contrib_safe), index=df.index, dtype="float64"
    )


def _expected_assist_per_key_pass(df):
    if not _has_columns(df, ["xA per 90", "Key passes per 90"]):
        return _nan_series(df)
    xa = _get_numeric(df, "xA per 90")
    kp = _get_numeric(df, "Key passes per 90")
    kp_safe = kp.where(kp > 0)
    return xa / kp_safe


def _completed_penalty_area_passes_per_90(df):
    if not _has_columns(df, ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]):
        return _nan_series(df)
    vol = _get_numeric(df, "Passes to penalty area per 90")
    acc = _get_numeric(df, "Accurate passes to penalty area, %")
    return vol * (acc / 100.0)


def _in_season_market_value_growth(df):
    if not _has_columns(df, ["mv_start_eur", "mv_end_eur"]):
        return _nan_series(df)
    start = _get_numeric(df, "mv_start_eur")
    end = _get_numeric(df, "mv_end_eur")
    start_safe = start.where(start > 0)
    return (end - start) / start_safe


def _injury_days_per_appearance(df):
    if not _has_columns(df, ["inj_days_out", "matches"]):
        return _nan_series(df)
    inj = _get_numeric(df, "inj_days_out")
    matches = _get_numeric(df, "matches")
    matches_safe = matches.where(matches > 0)
    return inj / matches_safe


def _successful_dribbles_per_90(df):
    if not _has_columns(df, ["Dribbles per 90", "Successful dribbles, %"]):
        return _nan_series(df)
    vol = _get_numeric(df, "Dribbles per 90")
    pct = _get_numeric(df, "Successful dribbles, %")
    return vol * (pct / 100.0)


def _won_offensive_duels_per_90(df):
    if not _has_columns(df, ["Offensive duels per 90", "Offensive duels won, %"]):
        return _nan_series(df)
    vol = _get_numeric(df, "Offensive duels per 90")
    pct = _get_numeric(df, "Offensive duels won, %")
    return vol * (pct / 100.0)


def _aerial_wins_per_90_height_scaled(df):
    if not _has_columns(df, ["Aerial duels per 90", "Aerial duels won, %", "height"]):
        return _nan_series(df)
    vol = _get_numeric(df, "Aerial duels per 90")
    pct = _get_numeric(df, "Aerial duels won, %")
    height = _get_numeric(df, "height")
    return (vol * (pct / 100.0)) * (height / 180.0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["goal_overperformance_ratio"] = _goal_overperformance_ratio(df)
    out["xg_z_within_competitive_level"] = _xg_z_within_competitive_level(df)
    out["log_value_per_expected_contribution"] = _log_value_per_expected_contribution(df)
    out["expected_assist_per_key_pass"] = _expected_assist_per_key_pass(df)
    out["completed_penalty_area_passes_per_90"] = _completed_penalty_area_passes_per_90(df)
    out["in_season_market_value_growth"] = _in_season_market_value_growth(df)
    out["injury_days_per_appearance"] = _injury_days_per_appearance(df)
    out["successful_dribbles_per_90"] = _successful_dribbles_per_90(df)
    out["won_offensive_duels_per_90"] = _won_offensive_duels_per_90(df)
    out["aerial_wins_per_90_height_scaled"] = _aerial_wins_per_90_height_scaled(df)
    return out