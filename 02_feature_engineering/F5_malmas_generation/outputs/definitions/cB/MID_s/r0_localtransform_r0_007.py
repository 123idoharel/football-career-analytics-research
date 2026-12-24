def _numeric_or_none(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _log_market_value_growth_season(df):
    start = _numeric_or_none(df, "mv_start_eur")
    end = _numeric_or_none(df, "mv_end_eur")
    if start is None or end is None:
        return _nan_series(df.index)
    start_pos = start.where(start > 0)
    end_pos = end.where(end > 0)
    ratio = end_pos / start_pos
    return np.log(ratio.where(ratio > 0)).astype(float)


def _log10_market_value_start(df):
    start = _numeric_or_none(df, "mv_start_eur")
    if start is None:
        return _nan_series(df.index)
    start_pos = start.where(start > 0)
    return np.log10(start_pos).astype(float)


def _finishing_overperformance_per90(df):
    goals = _numeric_or_none(df, "Goals per 90")
    xg = _numeric_or_none(df, "xG per 90")
    if goals is None or xg is None:
        return _nan_series(df.index)
    return (goals - xg).astype(float)


def _creation_overperformance_per90(df):
    assists = _numeric_or_none(df, "Assists per 90")
    xa = _numeric_or_none(df, "xA per 90")
    if assists is None or xa is None:
        return _nan_series(df.index)
    return (assists - xa).astype(float)


def _successful_dribbles_per90(df):
    dribbles = _numeric_or_none(df, "Dribbles per 90")
    pct = _numeric_or_none(df, "Successful dribbles, %")
    if dribbles is None or pct is None:
        return _nan_series(df.index)
    return (dribbles * pct / 100.0).astype(float)


def _low_shot_volume_conversion_flag(df):
    shots = _numeric_or_none(df, "Shots per 90")
    if shots is None:
        return _nan_series(df.index)
    threshold = shots.quantile(0.05)
    if pd.isna(threshold):
        return _nan_series(df.index)
    flag = (shots < threshold).astype(float)
    return flag.where(shots.notna())


def _minutes_per_appearance(df):
    minutes = _numeric_or_none(df, "minutes")
    matches = _numeric_or_none(df, "matches")
    if minutes is None or matches is None:
        return _nan_series(df.index)
    matches_pos = matches.where(matches > 0)
    return (minutes / matches_pos).astype(float)


def _log1p_injury_days_out(df):
    days = _numeric_or_none(df, "inj_days_out")
    if days is None:
        return _nan_series(df.index)
    days_valid = days.where(days > -1)
    return np.log1p(days_valid).astype(float)


def _progressive_passes_pct_rank(df):
    prog = _numeric_or_none(df, "Progressive passes per 90")
    if prog is None:
        return _nan_series(df.index)
    return prog.rank(pct=True, na_option="keep").astype(float)


def _long_pass_directness_ratio(df):
    long_len = _numeric_or_none(df, "Average long pass length, m")
    pass_len = _numeric_or_none(df, "Average pass length, m")
    if long_len is None or pass_len is None:
        return _nan_series(df.index)
    denom = pass_len.where(pass_len > 0)
    return (long_len / denom).astype(float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["log_market_value_growth_season"] = _log_market_value_growth_season(df)
    out["log10_market_value_start"] = _log10_market_value_start(df)
    out["finishing_overperformance_per90"] = _finishing_overperformance_per90(df)
    out["creation_overperformance_per90"] = _creation_overperformance_per90(df)
    out["successful_dribbles_per90"] = _successful_dribbles_per90(df)
    out["low_shot_volume_conversion_flag"] = _low_shot_volume_conversion_flag(df)
    out["minutes_per_appearance"] = _minutes_per_appearance(df)
    out["log1p_injury_days_out"] = _log1p_injury_days_out(df)
    out["progressive_passes_pct_rank"] = _progressive_passes_pct_rank(df)
    out["long_pass_directness_ratio"] = _long_pass_directness_ratio(df)
    return out