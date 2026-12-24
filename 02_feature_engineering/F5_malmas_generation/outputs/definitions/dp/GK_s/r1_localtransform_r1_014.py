def _num(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _nan_float(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _nan_object(df):
    return pd.Series(np.nan, index=df.index, dtype=object)


def _rel_to_group_mean(df, value_col, group_col):
    vals = _num(df, value_col)
    group_means = vals.groupby(df[group_col]).transform('mean')
    return vals - group_means


def _safe_ratio(numerator_col, denominator_col, df):
    num = _num(df, numerator_col)
    den = _num(df, denominator_col)
    den = den.where(den > 0)
    return num / den


def _feat_save_rate_vs_club_tier(df):
    if not _has_cols(df, ['Save rate, %', 'club_tier']):
        return _nan_float(df)
    return _rel_to_group_mean(df, 'Save rate, %', 'club_tier')


def _feat_long_minus_short_pass_accuracy_gap(df):
    if not _has_cols(df, ['Accurate long passes, %', 'Accurate short / medium passes, %']):
        return _nan_float(df)
    return _num(df, 'Accurate long passes, %') - _num(df, 'Accurate short / medium passes, %')


def _feat_exits_per_shot_faced(df):
    if not _has_cols(df, ['Exits per 90', 'Shots against per 90']):
        return _nan_float(df)
    return _safe_ratio('Exits per 90', 'Shots against per 90', df)


def _feat_vertical_pass_directness(df):
    if not _has_cols(df, ['Vertical passes per 90', 'Passes per 90']):
        return _nan_float(df)
    return _safe_ratio('Vertical passes per 90', 'Passes per 90', df)


def _feat_long_pass_distance_per_90(df):
    if not _has_cols(df, ['Long passes per 90', 'Average long pass length, m']):
        return _nan_float(df)
    return _num(df, 'Long passes per 90') * _num(df, 'Average long pass length, m')


def _feat_exits_vs_club_tier(df):
    if not _has_cols(df, ['Exits per 90', 'club_tier']):
        return _nan_float(df)
    return _rel_to_group_mean(df, 'Exits per 90', 'club_tier')


def _feat_age_career_stage_band(df):
    if not _has_cols(df, ['age']):
        return _nan_object(df)
    age = _num(df, 'age')
    valid = age > 0
    result = _nan_object(df)
    result = result.mask(valid & (age <= 22), 'developing')
    result = result.mask(valid & (age > 22) & (age <= 32), 'prime')
    result = result.mask(valid & (age > 32), 'veteran')
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out['save_rate_vs_club_tier'] = _feat_save_rate_vs_club_tier(df)
    out['long_minus_short_pass_accuracy_gap'] = _feat_long_minus_short_pass_accuracy_gap(df)
    out['exits_per_shot_faced'] = _feat_exits_per_shot_faced(df)
    out['vertical_pass_directness'] = _feat_vertical_pass_directness(df)
    out['long_pass_distance_per_90'] = _feat_long_pass_distance_per_90(df)
    out['exits_vs_club_tier'] = _feat_exits_vs_club_tier(df)
    out['age_career_stage_band'] = _feat_age_career_stage_band(df)
    return out