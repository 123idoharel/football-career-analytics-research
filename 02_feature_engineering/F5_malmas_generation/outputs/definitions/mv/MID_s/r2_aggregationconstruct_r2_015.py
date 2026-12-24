def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _tier_pctrank(df, value_col):
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    if 'tier' not in df.columns or value_col not in df.columns:
        return out
    vals = pd.to_numeric(df[value_col], errors='coerce')
    tmp = pd.DataFrame({'tier': df['tier'], 'val': vals}, index=df.index)
    out = tmp.groupby('tier')['val'].rank(pct=True, na_option='keep')
    return out.astype('float64')


def _log_mv_momentum(df):
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    start = _get_numeric(df, 'mv_season_start_eur')
    end = _get_numeric(df, 'mv_season_end_eur')
    if start is None or end is None:
        return out
    valid = (start > 0) & (end > 0)
    ratio = end.where(valid) / start.where(valid)
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    return np.log(ratio).astype('float64')


def _long_pass_share(df):
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    long_p = _get_numeric(df, 'Long passes per 90')
    passes = _get_numeric(df, 'Passes per 90')
    if long_p is None or passes is None:
        return out
    valid = passes > 0
    res = long_p.where(valid) / passes.where(valid)
    return res.replace([np.inf, -np.inf], np.nan).astype('float64')


def _shots_on_target_per_90(df):
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    shots = _get_numeric(df, 'Shots per 90')
    sot_pct = _get_numeric(df, 'Shots on target, %')
    if shots is None or sot_pct is None:
        return out
    return (shots * sot_pct / 100.0).astype('float64')


def derive_midfielder_features(df):
    feature_builders = {
        'log_market_value_momentum_within_season': _log_mv_momentum,
        'offensive_duel_win_pctrank_within_tier': lambda d: _tier_pctrank(d, 'Offensive duels won, %'),
        'long_pass_share_of_passing': _long_pass_share,
        'key_pass_pctrank_within_tier': lambda d: _tier_pctrank(d, 'Key passes per 90'),
        'interception_pctrank_within_tier': lambda d: _tier_pctrank(d, 'Interceptions per 90'),
        'deep_completion_pctrank_within_tier': lambda d: _tier_pctrank(d, 'Deep completions per 90'),
        'shots_on_target_per_90': _shots_on_target_per_90,
    }
    result = pd.DataFrame(index=df.index)
    for name, builder in feature_builders.items():
        result[name] = builder(df)
    return result