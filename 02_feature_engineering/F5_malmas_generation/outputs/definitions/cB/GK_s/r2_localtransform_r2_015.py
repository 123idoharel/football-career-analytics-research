def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _tier_median_deviation(values, tier):
    tier_median = values.groupby(tier).transform('median')
    return values - tier_median


def _completed_short_medium_passes_per_90(df):
    cols = ['Short / medium passes per 90', 'Accurate short / medium passes, %']
    if not _has_columns(df, cols):
        return None
    passes = _numeric(df, cols[0])
    accuracy = _numeric(df, cols[1])
    return passes * accuracy / 100


def _save_rate_tier_deviation(df):
    cols = ['Save rate, %', 'tier']
    if not _has_columns(df, cols):
        return None
    save_rate = _numeric(df, 'Save rate, %')
    return _tier_median_deviation(save_rate, df['tier'])


def _aerial_duels_tier_deviation(df):
    cols = ['Aerial duels per 90', 'tier']
    if not _has_columns(df, cols):
        return None
    aerial = _numeric(df, 'Aerial duels per 90')
    return _tier_median_deviation(aerial, df['tier'])


def _mv_end_tier_log_deviation(df):
    cols = ['mv_end_eur', 'tier']
    if not _has_columns(df, cols):
        return None
    mv = _numeric(df, 'mv_end_eur')
    positive_mv = mv.where(mv > 0)
    log_mv = np.log(positive_mv)
    return _tier_median_deviation(log_mv, df['tier'])


def _shots_against_tier_deviation(df):
    cols = ['Shots against per 90', 'tier']
    if not _has_columns(df, cols):
        return None
    shots = _numeric(df, 'Shots against per 90')
    return _tier_median_deviation(shots, df['tier'])


def _long_passes_tier_deviation(df):
    cols = ['Long passes per 90', 'tier']
    if not _has_columns(df, cols):
        return None
    long_passes = _numeric(df, 'Long passes per 90')
    return _tier_median_deviation(long_passes, df['tier'])


def _height_tier_deviation(df):
    cols = ['height', 'tier']
    if not _has_columns(df, cols):
        return None
    height = _numeric(df, 'height')
    return _tier_median_deviation(height, df['tier'])


def build_goalkeeper_derived_features(df):
    builders = {
        'completed_short_medium_passes_per_90': _completed_short_medium_passes_per_90,
        'save_rate_tier_deviation': _save_rate_tier_deviation,
        'aerial_duels_tier_deviation': _aerial_duels_tier_deviation,
        'mv_end_tier_log_deviation': _mv_end_tier_log_deviation,
        'shots_against_tier_deviation': _shots_against_tier_deviation,
        'long_passes_tier_deviation': _long_passes_tier_deviation,
        'height_tier_deviation': _height_tier_deviation,
    }

    out = pd.DataFrame(index=df.index)
    for name, builder in builders.items():
        result = builder(df)
        if result is not None:
            out[name] = pd.Series(result, index=df.index).astype(float)
    return out