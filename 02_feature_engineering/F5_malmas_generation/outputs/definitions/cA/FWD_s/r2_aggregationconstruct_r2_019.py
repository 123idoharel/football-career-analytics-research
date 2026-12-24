def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numer, denom):
    # Divide only where the denominator is strictly positive; otherwise NaN.
    return numer / denom.where(denom > 0)


def _group_zscore(values, key):
    grouped = values.groupby(key)
    mean = grouped.transform('mean')
    std = grouped.transform('std')
    return (values - mean) / std.where(std > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. completed_crosses_per_90
    name = 'completed_crosses_per_90'
    if _has_cols(df, ['Crosses per 90', 'Accurate crosses, %']):
        out[name] = _numeric_col(df, 'Crosses per 90') * _numeric_col(df, 'Accurate crosses, %') / 100
    else:
        out[name] = np.nan

    # 2. goals_minus_xg_per90
    name = 'goals_minus_xg_per90'
    if _has_cols(df, ['Goals per 90', 'xG per 90']):
        out[name] = _numeric_col(df, 'Goals per 90') - _numeric_col(df, 'xG per 90')
    else:
        out[name] = np.nan

    # 3. offensive_duels_won_per_90
    name = 'offensive_duels_won_per_90'
    if _has_cols(df, ['Offensive duels per 90', 'Offensive duels won, %']):
        out[name] = (_numeric_col(df, 'Offensive duels per 90')
                     * _numeric_col(df, 'Offensive duels won, %') / 100)
    else:
        out[name] = np.nan

    # 4. box_touches_converted_per_90
    name = 'box_touches_converted_per_90'
    if _has_cols(df, ['Touches in box per 90', 'Goal conversion, %']):
        out[name] = (_numeric_col(df, 'Touches in box per 90')
                     * _numeric_col(df, 'Goal conversion, %') / 100)
    else:
        out[name] = np.nan

    # 5. log_mv_end_zscore_within_club_tier
    name = 'log_mv_end_zscore_within_club_tier'
    if _has_cols(df, ['mv_end_eur', 'club_tier']):
        mv = _numeric_col(df, 'mv_end_eur')
        log_mv = np.log(mv.where(mv > 0))
        out[name] = _group_zscore(log_mv, df['club_tier'])
    else:
        out[name] = np.nan

    # 6. injury_days_per_appearance
    name = 'injury_days_per_appearance'
    if _has_cols(df, ['inj_days_out', 'matches']):
        out[name] = _safe_divide(_numeric_col(df, 'inj_days_out'),
                                 _numeric_col(df, 'matches'))
    else:
        out[name] = np.nan

    # 7. fouls_per_defensive_duel
    name = 'fouls_per_defensive_duel'
    if _has_cols(df, ['Fouls per 90', 'Defensive duels per 90']):
        out[name] = _safe_divide(_numeric_col(df, 'Fouls per 90'),
                                 _numeric_col(df, 'Defensive duels per 90'))
    else:
        out[name] = np.nan

    # 8. deep_pre_assist_share
    name = 'deep_pre_assist_share'
    req = ['Second assists per 90', 'Third assists per 90', 'Assists per 90']
    if _has_cols(df, req):
        a = _numeric_col(df, 'Assists per 90')
        s2 = _numeric_col(df, 'Second assists per 90')
        s3 = _numeric_col(df, 'Third assists per 90')
        denom = a + s2 + s3  # NaN propagates if any input is missing
        out[name] = _safe_divide(s2 + s3, denom)
    else:
        out[name] = np.nan

    # 9. non_penalty_goal_share_within_tier
    name = 'non_penalty_goal_share_within_tier'
    tier_key = None
    if 'tier' in df.columns:
        tier_key = df['tier']
    elif 'club_tier' in df.columns:
        tier_key = df['club_tier']
    if _has_cols(df, ['Non-penalty goals per 90', 'Goals per 90']) and tier_key is not None:
        share = _safe_divide(_numeric_col(df, 'Non-penalty goals per 90'),
                             _numeric_col(df, 'Goals per 90'))
        out[name] = share.groupby(tier_key).rank(pct=True)
    else:
        out[name] = np.nan

    # 10. final_third_entries_completed_zscore_within_club_tier
    name = 'final_third_entries_completed_zscore_within_club_tier'
    req = ['Accurate passes to final third, %', 'Passes to final third per 90', 'club_tier']
    if _has_cols(df, req):
        v = (_numeric_col(df, 'Passes to final third per 90')
             * _numeric_col(df, 'Accurate passes to final third, %') / 100)
        out[name] = _group_zscore(v, df['club_tier'])
    else:
        out[name] = np.nan

    return out