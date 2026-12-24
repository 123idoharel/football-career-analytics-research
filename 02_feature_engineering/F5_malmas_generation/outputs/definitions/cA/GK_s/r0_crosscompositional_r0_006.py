def _get_numeric_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col_name], errors="coerce").astype(float)


def _get_raw_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=object)
    return df[col_name]


def _safe_divide(numerator, denominator, valid_mask):
    num = numerator.where(valid_mask)
    den = denominator.where(valid_mask)
    result = num / den
    return result.replace([np.inf, -np.inf], np.nan)


def _shot_stopping_over_expectation_per_xg(df):
    prevented = _get_numeric_column(df, "Prevented goals per 90")
    xg_against = _get_numeric_column(df, "xG against per 90")
    valid = xg_against > 0
    return _safe_divide(prevented, xg_against, valid)


def _tier_relative_market_value_zscore(df):
    mv_end = _get_numeric_column(df, "mv_end_eur")
    tier = _get_raw_column(df, "tier")

    positive_mv = mv_end.where(mv_end > 0)
    log_mv = pd.Series(np.log(positive_mv.values), index=df.index, dtype=float)

    grouped = log_mv.groupby(tier)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")

    zscore = (log_mv - group_mean) / group_std.where(group_std > 0)
    zscore = zscore.where(mv_end.notna())
    return zscore.replace([np.inf, -np.inf], np.nan)


def _in_season_valuation_momentum(df):
    mv_start = _get_numeric_column(df, "mv_start_eur")
    mv_end = _get_numeric_column(df, "mv_end_eur")
    valid = mv_start > 0
    ratio = _safe_divide(mv_end, mv_start, valid)
    return (ratio - 1).where(valid)


def _exit_intensity_per_shot_faced(df):
    exits = _get_numeric_column(df, "Exits per 90")
    shots_against = _get_numeric_column(df, "Shots against per 90")
    valid = shots_against > 0
    return _safe_divide(exits, shots_against, valid)


def _directness_weighted_build_up_accuracy_gap(df):
    long_passes = _get_numeric_column(df, "Long passes per 90")
    passes = _get_numeric_column(df, "Passes per 90")
    short_acc = _get_numeric_column(df, "Accurate short / medium passes, %")
    long_acc = _get_numeric_column(df, "Accurate long passes, %")
    valid = passes > 0
    directness = _safe_divide(long_passes, passes, valid)
    accuracy_gap = short_acc - long_acc
    result = directness * accuracy_gap
    return result.where(valid).replace([np.inf, -np.inf], np.nan)


def _average_injury_spell_length_days(df):
    days_out = _get_numeric_column(df, "inj_days_out")
    inj_count = _get_numeric_column(df, "inj_count")
    valid = inj_count > 0
    return _safe_divide(days_out, inj_count, valid)


def _accurate_vertical_passes_per_90(df):
    vertical = _get_numeric_column(df, "Vertical passes per 90")
    accuracy = _get_numeric_column(df, "Accurate vertical passes, %")
    result = vertical * accuracy / 100.0
    return result.replace([np.inf, -np.inf], np.nan)


def _minutes_per_appearance_usage(df):
    minutes = _get_numeric_column(df, "minutes")
    matches = _get_numeric_column(df, "matches")
    valid = matches > 0
    return _safe_divide(minutes, matches, valid)


def derive_goalkeeper_features(df):
    features = {
        "shot_stopping_over_expectation_per_xg": _shot_stopping_over_expectation_per_xg(df),
        "tier_relative_market_value_zscore": _tier_relative_market_value_zscore(df),
        "in_season_valuation_momentum": _in_season_valuation_momentum(df),
        "exit_intensity_per_shot_faced": _exit_intensity_per_shot_faced(df),
        "directness_weighted_build_up_accuracy_gap": _directness_weighted_build_up_accuracy_gap(df),
        "average_injury_spell_length_days": _average_injury_spell_length_days(df),
        "accurate_vertical_passes_per_90": _accurate_vertical_passes_per_90(df),
        "minutes_per_appearance_usage": _minutes_per_appearance_usage(df),
    }
    return pd.DataFrame(features, index=df.index)