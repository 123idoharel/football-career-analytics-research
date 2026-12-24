def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _log_ratio_valuation_momentum(df):
    start = _numeric_column(df, "mv_season_start_eur")
    end = _numeric_column(df, "mv_season_end_eur")
    valid = (start > 0) & (end > 0)
    ratio = end.where(valid) / start.where(valid)
    return np.log(ratio).where(valid)


def _prevented_goals_percentile(df):
    s = _numeric_column(df, "Prevented goals per 90")
    count = s.notna().sum()
    if count == 0:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return s.rank(method="average") / count


def _successful_long_passes_per_90(df):
    volume = _numeric_column(df, "Long passes per 90")
    accuracy = _numeric_column(df, "Accurate long passes, %")
    return volume * (accuracy / 100.0)


def _shot_quality_faced(df):
    xg = _numeric_column(df, "xG against per 90")
    shots = _numeric_column(df, "Shots against per 90")
    return xg / shots.where(shots > 0)


def _avg_injury_spell_days(df):
    days = _numeric_column(df, "inj_days_out")
    count = _numeric_column(df, "inj_count")
    return days / count.where(count > 0)


def _log1p_inj_days_out(df):
    days = _numeric_column(df, "inj_days_out")
    return np.log1p(days.where(days > -1))


def _minutes_per_appearance(df):
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    return minutes / matches.where(matches > 0)


def _log1p_short_pass_failure(df):
    acc = _numeric_column(df, "Accurate short / medium passes, %")
    failure = 100.0 - acc
    return np.log1p(failure.where(failure > -1))


def _log10_mv_season_end(df):
    mv = _numeric_column(df, "mv_season_end_eur")
    return np.log10(mv.where(mv > 0))


def _age_beyond_goalkeeping_peak(df):
    age = _numeric_column(df, "age")
    return (age - 28.0).clip(lower=0)


def derive_goalkeeper_features(df):
    builders = {
        "valuation_momentum_log_ratio": _log_ratio_valuation_momentum,
        "prevented_goals_percentile": _prevented_goals_percentile,
        "successful_long_passes_per_90": _successful_long_passes_per_90,
        "shot_quality_faced": _shot_quality_faced,
        "avg_injury_spell_days": _avg_injury_spell_days,
        "log1p_inj_days_out": _log1p_inj_days_out,
        "minutes_per_appearance": _minutes_per_appearance,
        "log1p_short_pass_failure": _log1p_short_pass_failure,
        "log10_mv_season_end": _log10_mv_season_end,
        "age_beyond_goalkeeping_peak": _age_beyond_goalkeeping_peak,
    }
    out = {}
    for name, builder in builders.items():
        out[name] = builder(df).to_numpy(dtype=float)
    return pd.DataFrame(out, index=df.index)