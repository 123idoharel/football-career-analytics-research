def _numeric_or_none(df, column):
    if column not in df.columns:
        return None
    return pd.to_numeric(df[column], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _prog_passes_vs_peer_level_median(df):
    value = _numeric_or_none(df, "Progressive passes per 90")
    if value is None or "tier" not in df.columns or "club_tier" not in df.columns:
        return _nan_series(df)
    keys = [df["tier"], df["club_tier"]]
    cell_median = value.groupby(keys, dropna=False).transform("median")
    return (value - cell_median).where(value.notna() & cell_median.notna())


def _assist_luck_residual(df):
    xa = _numeric_or_none(df, "xA per 90")
    assists = _numeric_or_none(df, "Assists per 90")
    if xa is None or assists is None:
        return _nan_series(df)
    return xa - assists


def _two_way_defensive_share(df):
    defensive = _numeric_or_none(df, "Successful defensive actions per 90")
    attacking = _numeric_or_none(df, "Successful attacking actions per 90")
    if defensive is None or attacking is None:
        return _nan_series(df)
    total = defensive + attacking
    return _safe_divide(defensive, total)


def _average_shot_quality(df):
    xg = _numeric_or_none(df, "xG per 90")
    shots = _numeric_or_none(df, "Shots per 90")
    if xg is None or shots is None:
        return _nan_series(df)
    return _safe_divide(xg, shots)


def _minutes_per_appearance(df):
    minutes = _numeric_or_none(df, "minutes")
    matches = _numeric_or_none(df, "matches")
    if minutes is None or matches is None:
        return _nan_series(df)
    return _safe_divide(minutes, matches)


def _valuation_momentum_log_ratio(df):
    start = _numeric_or_none(df, "mv_start_eur")
    end = _numeric_or_none(df, "mv_end_eur")
    if start is None or end is None:
        return _nan_series(df)
    start_valid = start.where(start > 0)
    end_valid = end.where(end > 0)
    return np.log(end_valid) - np.log(start_valid)


def _long_injury_spell_flag(df):
    days = _numeric_or_none(df, "inj_max_days")
    if days is None:
        return _nan_series(df)
    flag = (days >= 60).astype("float64")
    return flag.where(days.notna())


def _elite_key_pass_tail_flag(df):
    key_passes = _numeric_or_none(df, "Key passes per 90")
    if key_passes is None:
        return _nan_series(df)
    threshold = key_passes.quantile(0.95)
    if pd.isna(threshold):
        return _nan_series(df)
    flag = (key_passes >= threshold).astype("float64")
    return flag.where(key_passes.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["prog_passes_vs_peer_level_median"] = _prog_passes_vs_peer_level_median(df)
    out["assist_luck_residual"] = _assist_luck_residual(df)
    out["two_way_defensive_share"] = _two_way_defensive_share(df)
    out["average_shot_quality"] = _average_shot_quality(df)
    out["minutes_per_appearance"] = _minutes_per_appearance(df)
    out["valuation_momentum_log_ratio"] = _valuation_momentum_log_ratio(df)
    out["long_injury_spell_flag"] = _long_injury_spell_flag(df)
    out["elite_key_pass_tail_flag"] = _elite_key_pass_tail_flag(df)
    return out