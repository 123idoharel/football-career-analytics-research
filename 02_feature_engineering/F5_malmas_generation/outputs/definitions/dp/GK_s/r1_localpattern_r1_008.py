def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _guarded_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def derive_keeper_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # log_valuation_vs_tier_mean
    valuation = _numeric_column(df, 'mv_season_start_eur')
    positive_valuation = valuation.where(valuation > 0)
    log_valuation = np.log(positive_valuation)
    if 'tier' in df.columns:
        tier_groups = df['tier']
    else:
        tier_groups = pd.Series(np.nan, index=idx)
    tier_mean_log = log_valuation.groupby(tier_groups).transform('mean')
    out['log_valuation_vs_tier_mean'] = log_valuation - tier_mean_log

    # long_pass_share_of_passes
    long_passes = _numeric_column(df, 'Long passes per 90')
    passes = _numeric_column(df, 'Passes per 90')
    out['long_pass_share_of_passes'] = _guarded_ratio(long_passes, passes)

    # exits_share_of_defensive_actions
    exits = _numeric_column(df, 'Exits per 90')
    successful_def = _numeric_column(df, 'Successful defensive actions per 90')
    out['exits_share_of_defensive_actions'] = _guarded_ratio(exits, successful_def)

    # exits_per_shot_faced_workload
    shots_against = _numeric_column(df, 'Shots against per 90')
    out['exits_per_shot_faced_workload'] = _guarded_ratio(exits, shots_against)

    # long_vs_short_completion_gap
    acc_long = _numeric_column(df, 'Accurate long passes, %')
    acc_short = _numeric_column(df, 'Accurate short / medium passes, %')
    out['long_vs_short_completion_gap'] = acc_long - acc_short

    # vertical_share_of_forward_passes
    vertical = _numeric_column(df, 'Vertical passes per 90')
    forward = _numeric_column(df, 'Forward passes per 90')
    out['vertical_share_of_forward_passes'] = _guarded_ratio(vertical, forward)

    # injury_days_per_appearance
    inj_days = _numeric_column(df, 'inj_days_out')
    matches = _numeric_column(df, 'matches')
    out['injury_days_per_appearance'] = _guarded_ratio(inj_days, matches)

    return out