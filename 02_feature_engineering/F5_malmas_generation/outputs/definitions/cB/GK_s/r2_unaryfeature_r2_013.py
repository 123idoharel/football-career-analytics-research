def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _tier_deviation(df, col):
    if not _has_columns(df, [col, 'tier']):
        return _nan_series(df)
    vals = _numeric(df, col)
    tier_median = vals.groupby(df['tier']).transform('median')
    return vals - tier_median


def _mv_log_change_within_season(df):
    if not _has_columns(df, ['mv_end_eur', 'mv_start_eur']):
        return _nan_series(df)
    end_val = _numeric(df, 'mv_end_eur')
    start_val = _numeric(df, 'mv_start_eur')
    end_pos = end_val.where(end_val > 0)
    start_pos = start_val.where(start_val > 0)
    return np.log(end_pos) - np.log(start_pos)


def _aerial_duels_won_per_90(df):
    if not _has_columns(df, ['Aerial duels per 90', 'Aerial duels won, %']):
        return _nan_series(df)
    per90 = _numeric(df, 'Aerial duels per 90')
    won_pct = _numeric(df, 'Aerial duels won, %')
    return per90 * won_pct / 100


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    out['mv_log_change_within_season'] = _mv_log_change_within_season(df)
    out['aerial_duels_won_per_90'] = _aerial_duels_won_per_90(df)
    out['shots_against_tier_deviation'] = _tier_deviation(df, 'Shots against per 90')
    out['exits_tier_deviation'] = _tier_deviation(df, 'Exits per 90')
    out['vertical_passes_tier_deviation'] = _tier_deviation(df, 'Vertical passes per 90')
    out['aerial_won_tier_deviation'] = _tier_deviation(df, 'Aerial duels won, %')
    out['height_tier_deviation'] = _tier_deviation(df, 'height')

    return out