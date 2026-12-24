def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype='float64')


def _safe_ratio(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _feat_mv_growth_log_ratio(df):
    name = 'mv_growth_log_ratio'
    if not _has_columns(df, ['mv_start_eur', 'mv_end_eur']):
        return _nan_series(df, name)
    start = _numeric(df, 'mv_start_eur')
    end = _numeric(df, 'mv_end_eur')
    valid = (end > 0) & (start > 0)
    ratio = end.where(valid) / start.where(valid)
    return np.log(ratio).rename(name)


def _feat_progressive_passes_tier_z(df):
    name = 'progressive_passes_tier_z'
    col = 'Progressive passes per 90'
    if not _has_columns(df, [col, 'tier', 'club_tier']):
        return _nan_series(df, name)
    x = _numeric(df, col)
    keys = [df['tier'], df['club_tier']]
    grp_mean = x.groupby(keys).transform('mean')
    grp_std = x.groupby(keys).transform('std')
    grp_std = grp_std.where(grp_std > 0)
    return ((x - grp_mean) / grp_std).rename(name)


def _feat_progressive_pass_share(df):
    name = 'progressive_pass_share'
    if not _has_columns(df, ['Progressive passes per 90', 'Passes per 90']):
        return _nan_series(df, name)
    num = _numeric(df, 'Progressive passes per 90')
    den = _numeric(df, 'Passes per 90')
    return _safe_ratio(num, den).rename(name)


def _feat_xA_per_key_pass(df):
    name = 'xA_per_key_pass'
    if not _has_columns(df, ['xA per 90', 'Key passes per 90']):
        return _nan_series(df, name)
    num = _numeric(df, 'xA per 90')
    den = _numeric(df, 'Key passes per 90')
    return _safe_ratio(num, den).rename(name)


def _feat_tackle_to_interception_style(df):
    name = 'tackle_to_interception_style'
    if not _has_columns(df, ['PAdj Sliding tackles', 'PAdj Interceptions']):
        return _nan_series(df, name)
    tackles = _numeric(df, 'PAdj Sliding tackles')
    intercepts = _numeric(df, 'PAdj Interceptions')
    total = tackles + intercepts
    return _safe_ratio(tackles, total).rename(name)


def _feat_injury_days_per_match(df):
    name = 'injury_days_per_match'
    if not _has_columns(df, ['inj_days_out', 'matches']):
        return _nan_series(df, name)
    inj = _numeric(df, 'inj_days_out')
    matches = _numeric(df, 'matches')
    return _safe_ratio(inj, matches).rename(name)


def _feat_minutes_tier_percentile(df):
    name = 'minutes_tier_percentile'
    if not _has_columns(df, ['minutes', 'tier']):
        return _nan_series(df, name)
    minutes = _numeric(df, 'minutes')
    return minutes.groupby(df['tier']).rank(pct=True).rename(name)


def _feat_card_to_foul_rate(df):
    name = 'card_to_foul_rate'
    if not _has_columns(df, ['Yellow cards per 90', 'Fouls per 90']):
        return _nan_series(df, name)
    cards = _numeric(df, 'Yellow cards per 90')
    fouls = _numeric(df, 'Fouls per 90')
    return _safe_ratio(cards, fouls).rename(name)


def build_derived_features(df):
    builders = [
        _feat_mv_growth_log_ratio,
        _feat_progressive_passes_tier_z,
        _feat_progressive_pass_share,
        _feat_xA_per_key_pass,
        _feat_tackle_to_interception_style,
        _feat_injury_days_per_match,
        _feat_minutes_tier_percentile,
        _feat_card_to_foul_rate,
    ]
    columns = {}
    for builder in builders:
        series = builder(df)
        columns[series.name] = series.reindex(df.index)
    return pd.DataFrame(columns, index=df.index)