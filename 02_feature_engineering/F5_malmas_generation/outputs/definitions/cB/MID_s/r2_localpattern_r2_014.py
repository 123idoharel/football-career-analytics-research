def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _get_tier(df):
    if 'tier' in df.columns:
        return df['tier']
    return pd.Series(np.nan, index=df.index, dtype='object')


def _within_tier_zscore(x, tier):
    x = x.astype('float64')
    if tier.notna().sum() == 0 or x.notna().sum() == 0:
        return pd.Series(np.nan, index=x.index, dtype='float64')
    g = x.groupby(tier)
    mu = g.transform('mean')
    sd = g.transform('std')
    z = (x - mu) / sd
    return z.where(sd > 0)


def _safe_ratio(num, den):
    den = den.astype('float64')
    return num.astype('float64') / den.where(den > 0)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    tier = _get_tier(df)

    # mv_end_log_tier_zscore
    mv = _get_numeric(df, 'mv_end_eur')
    log_mv = np.log(mv.where(mv > 0))
    out['mv_end_log_tier_zscore'] = _within_tier_zscore(log_mv, tier)

    # attacking_share_of_successful_actions
    att = _get_numeric(df, 'Successful attacking actions per 90')
    dfn = _get_numeric(df, 'Successful defensive actions per 90')
    den = att + dfn
    out['attacking_share_of_successful_actions'] = att / den.where(den > 0)

    # penalty_area_pass_rate
    pen_passes = _get_numeric(df, 'Passes to penalty area per 90')
    passes = _get_numeric(df, 'Passes per 90')
    out['penalty_area_pass_rate'] = _safe_ratio(pen_passes, passes)

    # backward_pass_share
    back_passes = _get_numeric(df, 'Back passes per 90')
    out['backward_pass_share'] = _safe_ratio(back_passes, passes)

    # key_passes_tier_zscore
    key_passes = _get_numeric(df, 'Key passes per 90')
    out['key_passes_tier_zscore'] = _within_tier_zscore(key_passes, tier)

    # long_pass_length_tier_zscore
    long_len = _get_numeric(df, 'Average long pass length, m')
    out['long_pass_length_tier_zscore'] = _within_tier_zscore(long_len, tier)

    # offensive_duel_success_tier_zscore
    off_duel = _get_numeric(df, 'Offensive duels won, %')
    out['offensive_duel_success_tier_zscore'] = _within_tier_zscore(off_duel, tier)

    # penalty_goals_per_90
    goals = _get_numeric(df, 'Goals per 90')
    np_goals = _get_numeric(df, 'Non-penalty goals per 90')
    out['penalty_goals_per_90'] = goals - np_goals

    return out