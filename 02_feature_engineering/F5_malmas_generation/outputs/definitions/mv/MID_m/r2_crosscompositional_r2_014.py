def _numeric_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numer, denom):
    denom_clean = denom.where(denom != 0)
    return numer / denom_clean


def _development_runway_tier_weighted_s1(df):
    age = _numeric_col(df, "age_s1")
    tier = _numeric_col(df, "tier_s1")
    valid_tier = tier.where(tier.between(1, 8))
    runway = (30 - age).clip(lower=0)
    return runway * (9 - valid_tier)


def _output_recent_vs_history_contrast(df):
    o_s1 = _numeric_col(df, "xG per 90_s1") + _numeric_col(df, "xA per 90_s1")
    pair_sums = []
    for k in range(2, 6):
        xg = _numeric_col(df, f"xG per 90_s{k}")
        xa = _numeric_col(df, f"xA per 90_s{k}")
        pair = (xg + xa).where(xg.notna() & xa.notna())
        pair_sums.append(pair)
    history = pd.concat(pair_sums, axis=1).mean(axis=1, skipna=True)
    return o_s1 - history


def _successful_progressive_passes_per_90_s1(df):
    volume = _numeric_col(df, "Progressive passes per 90_s1")
    accuracy = _numeric_col(df, "Accurate progressive passes, %_s1")
    return volume * (accuracy / 100)


def _final_third_completions_tier_weighted_s1(df):
    volume = _numeric_col(df, "Passes to final third per 90_s1")
    accuracy = _numeric_col(df, "Accurate passes to final third, %_s1")
    tier = _numeric_col(df, "tier_s1")
    valid_tier = tier.where(tier.between(1, 8))
    return volume * (accuracy / 100) * (9 - valid_tier)


def _aerial_duels_won_per_90_s1(df):
    volume = _numeric_col(df, "Aerial duels per 90_s1")
    win_pct = _numeric_col(df, "Aerial duels won, %_s1")
    return volume * (win_pct / 100)


def _deep_cross_completion_share_s1(df):
    deep = _numeric_col(df, "Deep completed crosses per 90_s1")
    crosses = _numeric_col(df, "Crosses per 90_s1")
    return _safe_divide(deep, crosses.where(crosses > 0))


def _availability_adjusted_minutes_s1(df):
    minutes = _numeric_col(df, "minutes_s1")
    inj = _numeric_col(df, "inj_days_out_s1")
    availability = (1 - inj / 365).clip(lower=0)
    return minutes * availability


def _box_touches_per_shot_s1(df):
    touches = _numeric_col(df, "Touches in box per 90_s1")
    shots = _numeric_col(df, "Shots per 90_s1")
    return _safe_divide(touches, shots.where(shots > 0))


def _defensive_duels_won_per_90_s1(df):
    volume = _numeric_col(df, "Defensive duels per 90_s1")
    win_pct = _numeric_col(df, "Defensive duels won, %_s1")
    return volume * (win_pct / 100)


def _log_valuation_per_unit_output_s1(df):
    mv = _numeric_col(df, "mv_season_end_eur_s1")
    xg = _numeric_col(df, "xG per 90_s1")
    xa = _numeric_col(df, "xA per 90_s1")
    output = (xg + xa).where((xg + xa) > 0)
    log_mv = np.log(mv.where(mv > 0))
    return _safe_divide(log_mv, output)


def derive_features(df):
    features = {
        "development_runway_tier_weighted_s1": _development_runway_tier_weighted_s1(df),
        "output_recent_vs_history_contrast": _output_recent_vs_history_contrast(df),
        "successful_progressive_passes_per_90_s1": _successful_progressive_passes_per_90_s1(df),
        "final_third_completions_tier_weighted_s1": _final_third_completions_tier_weighted_s1(df),
        "aerial_duels_won_per_90_s1": _aerial_duels_won_per_90_s1(df),
        "deep_cross_completion_share_s1": _deep_cross_completion_share_s1(df),
        "availability_adjusted_minutes_s1": _availability_adjusted_minutes_s1(df),
        "box_touches_per_shot_s1": _box_touches_per_shot_s1(df),
        "defensive_duels_won_per_90_s1": _defensive_duels_won_per_90_s1(df),
        "log_valuation_per_unit_output_s1": _log_valuation_per_unit_output_s1(df),
    }
    return pd.DataFrame(features, index=df.index)