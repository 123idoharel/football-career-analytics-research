def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _percent_product(df, count_col, pct_col):
    count = _numeric_column(df, count_col)
    pct = _numeric_column(df, pct_col)
    return count * pct / 100


def _ratio_guarded(df, numerator_col, denominator_col):
    num = _numeric_column(df, numerator_col)
    den = _numeric_column(df, denominator_col)
    valid = den > 0
    result = pd.Series(np.nan, index=df.index, dtype='float64')
    result[valid] = num[valid] / den[valid]
    return result


def _tier_pct_rank(df, value_col, group_col):
    values = _numeric_column(df, value_col)
    tiers = df[group_col]
    temp = pd.DataFrame({'value': values, 'tier': tiers}, index=df.index)

    def _rank_group(s):
        if s.notna().sum() > 1:
            return s.rank(pct=True)
        return pd.Series(np.nan, index=s.index, dtype='float64')

    result = temp.groupby('tier', dropna=True)['value'].transform(_rank_group)
    return result.astype('float64')


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    if _has_columns(df, ['Passes to penalty area per 90', 'Accurate passes to penalty area, %']):
        out['successful_penalty_area_passes_per90'] = _percent_product(
            df, 'Passes to penalty area per 90', 'Accurate passes to penalty area, %')
    else:
        out['successful_penalty_area_passes_per90'] = _nan_series(df)

    if _has_columns(df, ['Crosses per 90', 'Accurate crosses, %']):
        out['successful_crosses_per90'] = _percent_product(
            df, 'Crosses per 90', 'Accurate crosses, %')
    else:
        out['successful_crosses_per90'] = _nan_series(df)

    if _has_columns(df, ['Offensive duels per 90', 'Offensive duels won, %']):
        out['successful_offensive_duels_per90'] = _percent_product(
            df, 'Offensive duels per 90', 'Offensive duels won, %')
    else:
        out['successful_offensive_duels_per90'] = _nan_series(df)

    if _has_columns(df, ['Defensive duels per 90', 'Defensive duels won, %']):
        out['successful_defensive_duels_per90'] = _percent_product(
            df, 'Defensive duels per 90', 'Defensive duels won, %')
    else:
        out['successful_defensive_duels_per90'] = _nan_series(df)

    if _has_columns(df, ['Fouls suffered per 90', 'Fouls per 90']):
        out['fouls_drawn_to_committed_ratio'] = _ratio_guarded(
            df, 'Fouls suffered per 90', 'Fouls per 90')
    else:
        out['fouls_drawn_to_committed_ratio'] = _nan_series(df)

    if _has_columns(df, ['Accurate passes to final third, %', 'Passes to final third per 90']):
        out['successful_final_third_entries_per90'] = _percent_product(
            df, 'Passes to final third per 90', 'Accurate passes to final third, %')
    else:
        out['successful_final_third_entries_per90'] = _nan_series(df)

    if _has_columns(df, ['Progressive runs per 90', 'tier']):
        out['progressive_runs_pct_rank_within_tier'] = _tier_pct_rank(
            df, 'Progressive runs per 90', 'tier')
    else:
        out['progressive_runs_pct_rank_within_tier'] = _nan_series(df)

    if _has_columns(df, ['Passes per 90', 'Accurate passes, %']):
        out['successful_passes_per90'] = _percent_product(
            df, 'Passes per 90', 'Accurate passes, %')
    else:
        out['successful_passes_per90'] = _nan_series(df)

    return out