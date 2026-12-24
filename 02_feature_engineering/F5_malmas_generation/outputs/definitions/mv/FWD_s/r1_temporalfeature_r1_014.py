def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _clean_inf(s):
    return s.replace([np.inf, -np.inf], np.nan)


def _log_positive(s):
    s = pd.to_numeric(s, errors='coerce')
    return np.log(s.where(s > 0))


def _grouped_zscore(values, keys):
    grp_mean = values.groupby(keys).transform('mean')
    grp_std = values.groupby(keys).transform('std')
    grp_std = grp_std.where(grp_std > 0)
    z = (values - grp_mean) / grp_std
    return _clean_inf(z)


def _market_price_vs_chance_output(df):
    base = ['mv_season_end_eur', 'xG per 90', 'xA per 90']
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    if not _has_columns(df, base):
        return out
    log_mv = _log_positive(df['mv_season_end_eur'])
    chance = _numeric(df, 'xG per 90') + _numeric(df, 'xA per 90')
    chance = chance.where(chance > 0)
    log_chance = np.log(chance)
    return _clean_inf(log_mv - log_chance)


def _mv_end_log_age_zscore(df):
    base = ['mv_season_end_eur', 'age']
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    if not _has_columns(df, base):
        return out
    log_mv = _log_positive(df['mv_season_end_eur'])
    return _grouped_zscore(log_mv, df['age'])


def _injury_severity_per_spell(df):
    base = ['inj_count', 'inj_days_out']
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    if not _has_columns(df, base):
        return out
    count = _numeric(df, 'inj_count')
    days = _numeric(df, 'inj_days_out')
    count = count.where(count > 0)
    return _clean_inf(days / count)


def _shots_on_target_per_90(df):
    base = ['Shots per 90', 'Shots on target, %']
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    if not _has_columns(df, base):
        return out
    shots = _numeric(df, 'Shots per 90')
    pct = _numeric(df, 'Shots on target, %')
    return _clean_inf(shots * pct / 100)


def _mv_end_log_club_tier_zscore(df):
    base = ['mv_season_end_eur', 'club_tier']
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    if not _has_columns(df, base):
        return out
    log_mv = _log_positive(df['mv_season_end_eur'])
    return _grouped_zscore(log_mv, df['club_tier'])


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result['market_price_vs_chance_output'] = _market_price_vs_chance_output(df)
    result['mv_end_log_age_zscore'] = _mv_end_log_age_zscore(df)
    result['injury_severity_per_spell'] = _injury_severity_per_spell(df)
    result['shots_on_target_per_90'] = _shots_on_target_per_90(df)
    result['mv_end_log_club_tier_zscore'] = _mv_end_log_club_tier_zscore(df)
    return result