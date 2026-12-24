def _safe_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _tier_deviation(df, col):
    values = _safe_numeric(df, col)
    if 'tier' not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype='float64')
    tier_key = df['tier']
    tier_medians = values.groupby(tier_key).transform('median')
    return values - tier_medians


def _complement_percent(df, col):
    values = _safe_numeric(df, col)
    return 100 - values


def _pass_error_rate_inputs_exist(df, col):
    return col in df.columns


def derive_goalkeeper_features(df):
    result = pd.DataFrame(index=df.index)

    result['save_rate_tier_deviation'] = _tier_deviation(df, 'Save rate, %')
    result['conceded_goals_tier_deviation'] = _tier_deviation(df, 'Conceded goals per 90')
    result['xg_against_tier_deviation'] = _tier_deviation(df, 'xG against per 90')
    result['short_pass_error_rate'] = _complement_percent(df, 'Accurate short / medium passes, %')
    result['overall_pass_error_rate'] = _complement_percent(df, 'Accurate passes, %')
    result['long_pass_length_tier_deviation'] = _tier_deviation(df, 'Average long pass length, m')

    return result