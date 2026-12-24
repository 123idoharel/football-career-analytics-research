def _get_numeric_series(df, column):
    if column not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[column], errors="coerce")


def _assign_labels(values, rules):
    result = pd.Series(np.nan, index=values.index, dtype="object")
    for mask, label in rules:
        result.loc[mask & values.notna()] = label
    return result


def _band_shot_stopping_over_expectation(series):
    rules = [
        (series < -0.10, "under_expectation"),
        ((series >= -0.10) & (series <= 0.10), "in_line"),
        (series > 0.10, "over_expectation"),
    ]
    return _assign_labels(series, rules)


def _band_save_rate_performance(series):
    rules = [
        (series < 65, "low"),
        ((series >= 65) & (series < 74.6), "average"),
        (series >= 74.6, "elite"),
    ]
    return _assign_labels(series, rules)


def _log_short_pass_error_rate(series):
    failure = 100 - series
    failure = failure.where(failure >= 0)
    return np.log1p(failure)


def _flag_high_danger_exposure(series):
    rules = [
        (series >= 1.47, "high"),
        (series < 1.47, "standard"),
    ]
    return _assign_labels(series, rules)


def _band_career_stage(series):
    rules = [
        (series < 15, "invalid"),
        ((series >= 15) & (series < 23), "young"),
        ((series >= 23) & (series < 30), "prime"),
        (series >= 30, "veteran"),
    ]
    return _assign_labels(series, rules)


def _band_playing_time_reliability(series):
    rules = [
        (series < 900, "low_sample"),
        ((series >= 900) & (series < 2000), "partial"),
        (series >= 2000, "full_season"),
    ]
    return _assign_labels(series, rules)


def _band_injury_burden(series):
    rules = [
        (series == 0, "none"),
        ((series >= 1) & (series <= 30), "short"),
        (series > 30, "long"),
    ]
    return _assign_labels(series, rules)


def _log10_market_value(series):
    return np.log10(series.where(series > 0))


def _band_sweeper_activity(series):
    rules = [
        (series < 1.31, "low"),
        ((series >= 1.31) & (series <= 2.10), "medium"),
        (series > 2.10, "high"),
    ]
    return _assign_labels(series, rules)


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    prevented = _get_numeric_series(df, "Prevented goals per 90")
    out["shot_stopping_over_expectation_band"] = _band_shot_stopping_over_expectation(prevented)

    save_rate = _get_numeric_series(df, "Save rate, %")
    out["save_rate_performance_band"] = _band_save_rate_performance(save_rate)

    short_pass = _get_numeric_series(df, "Accurate short / medium passes, %")
    out["short_pass_error_rate_log"] = _log_short_pass_error_rate(short_pass)

    xg_against = _get_numeric_series(df, "xG against per 90")
    out["high_danger_shot_exposure_flag"] = _flag_high_danger_exposure(xg_against)

    age = _get_numeric_series(df, "age")
    out["career_stage_band"] = _band_career_stage(age)

    minutes = _get_numeric_series(df, "minutes")
    out["playing_time_reliability_band"] = _band_playing_time_reliability(minutes)

    inj_days = _get_numeric_series(df, "inj_days_out")
    out["injury_burden_band"] = _band_injury_burden(inj_days)

    mv = _get_numeric_series(df, "mv_season_start_eur")
    out["log10_market_value_season_start"] = _log10_market_value(mv)

    exits = _get_numeric_series(df, "Exits per 90")
    out["sweeper_activity_band"] = _band_sweeper_activity(exits)

    return out