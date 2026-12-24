def _required_present(df, cols):
    return all(c in df.columns for c in cols)


def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _safe_divide(numerator, denominator):
    denom = pd.to_numeric(denominator, errors='coerce').replace(0, np.nan)
    return numerator / denom


def _group_zscore(values, groups):
    grouped = values.groupby(groups)
    group_mean = grouped.transform('mean')
    group_std = grouped.transform('std')
    z = (values - group_mean) / group_std
    valid_std = group_std.notna() & (group_std != 0)
    return z.where(valid_std)


def derive_features(df):
    index = df.index
    result = {}

    # xA_per90_tier_zscore
    name = 'xA_per90_tier_zscore'
    if _required_present(df, ['xA per 90', 'tier']):
        xa = _to_numeric(df, 'xA per 90')
        result[name] = _group_zscore(xa, df['tier'])
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # goals_minus_xG_per90
    name = 'goals_minus_xG_per90'
    if _required_present(df, ['Goals per 90', 'xG per 90']):
        result[name] = _to_numeric(df, 'Goals per 90') - _to_numeric(df, 'xG per 90')
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # xA_per_key_pass
    name = 'xA_per_key_pass'
    if _required_present(df, ['xA per 90', 'Key passes per 90']):
        result[name] = _safe_divide(
            _to_numeric(df, 'xA per 90'), _to_numeric(df, 'Key passes per 90')
        )
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # progressive_pass_share
    name = 'progressive_pass_share'
    if _required_present(df, ['Progressive passes per 90', 'Passes per 90']):
        result[name] = _safe_divide(
            _to_numeric(df, 'Progressive passes per 90'), _to_numeric(df, 'Passes per 90')
        )
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # offensive_duel_workload_share
    name = 'offensive_duel_workload_share'
    if _required_present(df, ['Offensive duels per 90', 'Defensive duels per 90']):
        off = _to_numeric(df, 'Offensive duels per 90')
        dfn = _to_numeric(df, 'Defensive duels per 90')
        result[name] = _safe_divide(off, off + dfn)
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # minutes_per_available_match_share
    name = 'minutes_per_available_match_share'
    if _required_present(df, ['minutes', 'matches']):
        result[name] = _safe_divide(
            _to_numeric(df, 'minutes'), _to_numeric(df, 'matches') * 90
        )
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # avg_days_per_injury_spell
    name = 'avg_days_per_injury_spell'
    if _required_present(df, ['inj_days_out', 'inj_count']):
        result[name] = _safe_divide(
            _to_numeric(df, 'inj_days_out'), _to_numeric(df, 'inj_count')
        )
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # market_value_season_growth
    name = 'market_value_season_growth'
    if _required_present(df, ['mv_start_eur', 'mv_end_eur']):
        start = _to_numeric(df, 'mv_start_eur')
        end = _to_numeric(df, 'mv_end_eur')
        result[name] = _safe_divide(end - start, start)
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # log_market_value_tier_zscore
    name = 'log_market_value_tier_zscore'
    if _required_present(df, ['mv_end_eur', 'tier']):
        mv = _to_numeric(df, 'mv_end_eur')
        log_mv = np.log(mv.where(mv > 0))
        result[name] = _group_zscore(log_mv, df['tier'])
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    # attacking_duel_wins_per_shot
    name = 'attacking_duel_wins_per_shot'
    if _required_present(df, ['Offensive duels won, %', 'Offensive duels per 90', 'Shots per 90']):
        won_rate = _to_numeric(df, 'Offensive duels won, %') / 100
        off_per90 = _to_numeric(df, 'Offensive duels per 90')
        shots = _to_numeric(df, 'Shots per 90')
        result[name] = _safe_divide(won_rate * off_per90, shots)
    else:
        result[name] = pd.Series(np.nan, index=index, dtype='float64')

    return pd.DataFrame(result, index=index)