def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _all_columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _mv_season_log_growth_s1(df):
    cols = ["mv_start_eur_s1", "mv_end_eur_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    start = _get_numeric(df, "mv_start_eur_s1")
    end = _get_numeric(df, "mv_end_eur_s1")
    valid = (start > 0) & (end > 0)
    return np.log(end.where(valid)) - np.log(start.where(valid))


def _completed_long_passes_per90_s1(df):
    cols = ["Accurate long passes, %_s1", "Long passes per 90_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    pct = _get_numeric(df, "Accurate long passes, %_s1")
    per90 = _get_numeric(df, "Long passes per 90_s1")
    return per90 * pct / 100.0


def _completed_penalty_area_passes_per90_s1(df):
    cols = ["Passes to penalty area per 90_s1", "Accurate passes to penalty area, %_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    per90 = _get_numeric(df, "Passes to penalty area per 90_s1")
    pct = _get_numeric(df, "Accurate passes to penalty area, %_s1")
    return per90 * pct / 100.0


def _tier_adjusted_successful_dribbles_s1(df):
    cols = ["Dribbles per 90_s1", "Successful dribbles, %_s1", "tier_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    dribbles = _get_numeric(df, "Dribbles per 90_s1")
    pct = _get_numeric(df, "Successful dribbles, %_s1")
    tier = _get_numeric(df, "tier_s1")
    tier_safe = tier.where(tier != 0)
    successful = dribbles * pct / 100.0
    return successful / tier_safe


def _aerial_duels_won_per90_s1(df):
    cols = ["Aerial duels per 90_s1", "Aerial duels won, %_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    per90 = _get_numeric(df, "Aerial duels per 90_s1")
    pct = _get_numeric(df, "Aerial duels won, %_s1")
    return per90 * pct / 100.0


def _mean_injury_spell_days_s1(df):
    cols = ["inj_days_out_s1", "inj_count_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    days = _get_numeric(df, "inj_days_out_s1")
    count = _get_numeric(df, "inj_count_s1")
    count_valid = count.where(count > 0)
    return days / count_valid


def _minutes_per_appearance_s1(df):
    cols = ["minutes_s1", "matches_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    minutes = _get_numeric(df, "minutes_s1")
    matches = _get_numeric(df, "matches_s1")
    matches_valid = matches.where(matches > 0)
    return minutes / matches_valid


def _xA_per_key_pass_tier_adjusted_s1(df):
    cols = ["xA per 90_s1", "Key passes per 90_s1", "tier_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    xa = _get_numeric(df, "xA per 90_s1")
    kp = _get_numeric(df, "Key passes per 90_s1")
    tier = _get_numeric(df, "tier_s1")
    kp_valid = kp.where(kp > 0)
    tier_valid = tier.where(tier > 0)
    return (xa / kp_valid) / tier_valid


def _progressive_carry_to_pass_ratio_s1(df):
    cols = ["Progressive runs per 90_s1", "Accurate progressive passes, %_s1", "Progressive passes per 90_s1"]
    if not _all_columns_present(df, cols):
        return _nan_series(df)
    runs = _get_numeric(df, "Progressive runs per 90_s1")
    passes = _get_numeric(df, "Progressive passes per 90_s1")
    passes_valid = passes.where(passes > 0)
    return runs / passes_valid


def derive_features(df):
    feature_builders = {
        "mv_season_log_growth_s1": _mv_season_log_growth_s1,
        "completed_long_passes_per90_s1": _completed_long_passes_per90_s1,
        "completed_penalty_area_passes_per90_s1": _completed_penalty_area_passes_per90_s1,
        "tier_adjusted_successful_dribbles_s1": _tier_adjusted_successful_dribbles_s1,
        "aerial_duels_won_per90_s1": _aerial_duels_won_per90_s1,
        "mean_injury_spell_days_s1": _mean_injury_spell_days_s1,
        "minutes_per_appearance_s1": _minutes_per_appearance_s1,
        "xA_per_key_pass_tier_adjusted_s1": _xA_per_key_pass_tier_adjusted_s1,
        "progressive_carry_to_pass_ratio_s1": _progressive_carry_to_pass_ratio_s1,
    }
    result = {}
    for name, builder in feature_builders.items():
        result[name] = builder(df).reindex(df.index)
    return pd.DataFrame(result, index=df.index)