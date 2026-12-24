def _get_numeric_column(df, col_name):
    if col_name not in df.columns:
        return None
    return pd.to_numeric(df[col_name], errors='coerce')


def _missing_feature(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _saves_per_90(df):
    shots = _get_numeric_column(df, 'Shots against per 90')
    save_rate = _get_numeric_column(df, 'Save rate, %')
    if shots is None or save_rate is None:
        return _missing_feature(df)
    return shots * save_rate / 100


def _conceded_to_xg_against_ratio(df):
    conceded = _get_numeric_column(df, 'Conceded goals per 90')
    xg_against = _get_numeric_column(df, 'xG against per 90')
    if conceded is None or xg_against is None:
        return _missing_feature(df)
    return conceded / xg_against.where(xg_against > 0)


def _aerial_duels_won_per_90(df):
    aerial = _get_numeric_column(df, 'Aerial duels per 90')
    aerial_pct = _get_numeric_column(df, 'Aerial duels won, %')
    if aerial is None or aerial_pct is None:
        return _missing_feature(df)
    return aerial * aerial_pct / 100


def _market_value_start_log_tier_relative(df):
    mv = _get_numeric_column(df, 'mv_start_eur')
    if mv is None or 'tier' not in df.columns:
        return _missing_feature(df)
    log_mv = np.log10(mv.where(mv > 0))
    tier_mean = log_mv.groupby(df['tier']).transform('mean')
    return log_mv - tier_mean


def _total_shots_faced_season(df):
    shots = _get_numeric_column(df, 'Shots against per 90')
    minutes = _get_numeric_column(df, 'minutes')
    if shots is None or minutes is None:
        return _missing_feature(df)
    return shots * minutes / 90


def _minutes_per_appearance(df):
    minutes = _get_numeric_column(df, 'minutes')
    matches = _get_numeric_column(df, 'matches')
    if minutes is None or matches is None:
        return _missing_feature(df)
    return minutes / matches.where(matches > 0)


def _injury_days_single_spell_share(df):
    max_days = _get_numeric_column(df, 'inj_max_days')
    days_out = _get_numeric_column(df, 'inj_days_out')
    if max_days is None or days_out is None:
        return _missing_feature(df)
    return max_days / days_out.where(days_out > 0)


def _clean_sheet_rate_per_goal_conceded(df):
    cs_rate = _get_numeric_column(df, 'clean_sheet_rate')
    conceded = _get_numeric_column(df, 'Conceded goals per 90')
    if cs_rate is None or conceded is None:
        return _missing_feature(df)
    return cs_rate / conceded.where(conceded > 0)


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)
    out['saves_per_90'] = _saves_per_90(df)
    out['conceded_to_xg_against_ratio'] = _conceded_to_xg_against_ratio(df)
    out['aerial_duels_won_per_90'] = _aerial_duels_won_per_90(df)
    out['market_value_start_log_tier_relative'] = _market_value_start_log_tier_relative(df)
    out['total_shots_faced_season'] = _total_shots_faced_season(df)
    out['minutes_per_appearance'] = _minutes_per_appearance(df)
    out['injury_days_single_spell_share'] = _injury_days_single_spell_share(df)
    out['clean_sheet_rate_per_goal_conceded'] = _clean_sheet_rate_per_goal_conceded(df)
    return out