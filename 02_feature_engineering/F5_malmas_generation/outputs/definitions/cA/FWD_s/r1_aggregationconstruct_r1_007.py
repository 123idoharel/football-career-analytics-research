def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _group_rank_pct(df, group_col, value_col):
    if not _has_columns(df, [group_col, value_col]):
        return _nan_series(df)
    vals = _to_numeric_series(df, value_col)
    key = df[group_col]
    out = vals.groupby(key).rank(pct=True)
    return out.reindex(df.index).astype('float64')


def _ratio_to_group_median(df, group_col, value_col):
    if not _has_columns(df, [group_col, value_col]):
        return _nan_series(df)
    vals = _to_numeric_series(df, value_col)
    key = df[group_col]
    med = vals.groupby(key).transform('median')
    ratio = vals / med
    ratio = ratio.where(med > 0)
    return ratio.reindex(df.index).astype('float64')


def _group_zscore(df, group_col, value_col):
    if not _has_columns(df, [group_col, value_col]):
        return _nan_series(df)
    vals = _to_numeric_series(df, value_col)
    grp = vals.groupby(df[group_col])
    mean = grp.transform('mean')
    std = grp.transform('std')
    z = (vals - mean) / std
    z = z.where(std > 0)
    return z.reindex(df.index).astype('float64')


def _group_deviation_from_mean(df, group_col, value_col):
    if not _has_columns(df, [group_col, value_col]):
        return _nan_series(df)
    vals = _to_numeric_series(df, value_col)
    mean = vals.groupby(df[group_col]).transform('mean')
    dev = vals - mean
    return dev.reindex(df.index).astype('float64')


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out['passes_to_penalty_area_percentile_within_club_tier'] = _group_rank_pct(
        df, 'club_tier', 'Passes to penalty area per 90')

    out['shots_per90_ratio_to_tier_median'] = _ratio_to_group_median(
        df, 'tier', 'Shots per 90')

    out['goal_conversion_percentile_within_tier'] = _group_rank_pct(
        df, 'tier', 'Goal conversion, %')

    out['defensive_duels_percentile_within_tier'] = _group_rank_pct(
        df, 'tier', 'Defensive duels per 90')

    out['aerial_duel_success_zscore_within_club_tier'] = _group_zscore(
        df, 'club_tier', 'Aerial duels won, %')

    out['final_third_pass_accuracy_deviation_from_club_tier_mean'] = _group_deviation_from_mean(
        df, 'club_tier', 'Accurate passes to final third, %')

    out['deep_completions_percentile_within_club_tier'] = _group_rank_pct(
        df, 'club_tier', 'Deep completions per 90')

    out['fouls_suffered_percentile_within_tier'] = _group_rank_pct(
        df, 'tier', 'Fouls suffered per 90')

    out['progressive_passes_ratio_to_tier_median'] = _ratio_to_group_median(
        df, 'tier', 'Progressive passes per 90')

    return out