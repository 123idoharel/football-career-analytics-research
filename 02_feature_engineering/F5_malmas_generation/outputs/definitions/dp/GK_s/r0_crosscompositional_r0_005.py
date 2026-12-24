def _numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _safe_ratio(numerator, denominator):
    denominator_positive = denominator.where(denominator > 0)
    return numerator / denominator_positive


def _missing_feature(index):
    return pd.Series(np.nan, index=index, dtype='float64')


def derive_goalkeeper_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    conceded = _numeric_series(df, 'Conceded goals per 90')
    xg_against = _numeric_series(df, 'xG against per 90')
    shots_against = _numeric_series(df, 'Shots against per 90')
    long_passes = _numeric_series(df, 'Long passes per 90')
    passes = _numeric_series(df, 'Passes per 90')
    exits = _numeric_series(df, 'Exits per 90')
    minutes = _numeric_series(df, 'minutes')
    matches = _numeric_series(df, 'matches')
    mv_season_start = _numeric_series(df, 'mv_season_start_eur')
    mv_pre_transfer = _numeric_series(df, 'mv_pre_transfer_eur')
    tier = _numeric_series(df, 'tier')
    tier_d = _numeric_series(df, 'tier_d')
    club_tier = _numeric_series(df, 'club_tier')
    club_tier_d = _numeric_series(df, 'club_tier_d')

    # conceded_to_xg_against_ratio
    if conceded is not None and xg_against is not None:
        out['conceded_to_xg_against_ratio'] = _safe_ratio(conceded, xg_against)
    else:
        out['conceded_to_xg_against_ratio'] = _missing_feature(index)

    # average_shot_quality_faced
    if xg_against is not None and shots_against is not None:
        out['average_shot_quality_faced'] = _safe_ratio(xg_against, shots_against)
    else:
        out['average_shot_quality_faced'] = _missing_feature(index)

    # conceded_vs_tier_median
    if conceded is not None and 'tier' in df.columns:
        tier_key = df['tier']
        tier_median = conceded.groupby(tier_key).transform('median')
        out['conceded_vs_tier_median'] = conceded - tier_median
    else:
        out['conceded_vs_tier_median'] = _missing_feature(index)

    # league_tier_step
    if tier_d is not None and tier is not None:
        out['league_tier_step'] = tier_d - tier
    else:
        out['league_tier_step'] = _missing_feature(index)

    # club_tier_step
    if club_tier_d is not None and club_tier is not None:
        out['club_tier_step'] = club_tier_d - club_tier
    else:
        out['club_tier_step'] = _missing_feature(index)

    # share_of_available_match_time
    if minutes is not None and matches is not None:
        out['share_of_available_match_time'] = _safe_ratio(minutes, matches * 90)
    else:
        out['share_of_available_match_time'] = _missing_feature(index)

    # long_pass_share_of_distribution
    if long_passes is not None and passes is not None:
        out['long_pass_share_of_distribution'] = _safe_ratio(long_passes, passes)
    else:
        out['long_pass_share_of_distribution'] = _missing_feature(index)

    # sweeping_intensity_per_shot_faced
    if exits is not None and shots_against is not None:
        out['sweeping_intensity_per_shot_faced'] = _safe_ratio(exits, shots_against)
    else:
        out['sweeping_intensity_per_shot_faced'] = _missing_feature(index)

    # valuation_momentum_log_ratio
    if mv_pre_transfer is not None and mv_season_start is not None:
        valid_pre = mv_pre_transfer.where(mv_pre_transfer > 0)
        valid_start = mv_season_start.where(mv_season_start > 0)
        out['valuation_momentum_log_ratio'] = np.log(valid_pre / valid_start)
    else:
        out['valuation_momentum_log_ratio'] = _missing_feature(index)

    return out