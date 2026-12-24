def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _log_mv_season_end(df):
    end = _get_numeric(df, 'mv_season_end_eur')
    if end is None:
        return _nan_series(df)
    end_pos = end.where(end > 0)
    return np.log(end_pos)


def _valuation_momentum_log(df):
    start = _get_numeric(df, 'mv_season_start_eur')
    end = _get_numeric(df, 'mv_season_end_eur')
    if start is None or end is None:
        return _nan_series(df)
    mask = (start > 0) & (end > 0)
    ratio = end.where(mask) / start.where(mask)
    return np.log(ratio)


def _progression_mode_share(df):
    passes = _get_numeric(df, 'Progressive passes per 90')
    runs = _get_numeric(df, 'Progressive runs per 90')
    if passes is None or runs is None:
        return _nan_series(df)
    total = passes + runs
    return runs / total.where(total > 0)


def _age_vs_tier_median(df):
    age = _get_numeric(df, 'age')
    if age is None or 'tier' not in df.columns:
        return _nan_series(df)
    tier = df['tier']
    tier_median = age.groupby(tier).transform('median')
    return age - tier_median


def _progressive_pass_tier_percentile(df):
    passes = _get_numeric(df, 'Progressive passes per 90')
    if passes is None or 'tier' not in df.columns:
        return _nan_series(df)
    return passes.groupby(df['tier']).rank(pct=True)


def _injury_single_spell_share(df):
    max_days = _get_numeric(df, 'inj_max_days')
    days_out = _get_numeric(df, 'inj_days_out')
    if max_days is None or days_out is None:
        return _nan_series(df)
    return max_days / days_out.where(days_out > 0)


def _injury_days_per_match(df):
    days_out = _get_numeric(df, 'inj_days_out')
    matches = _get_numeric(df, 'matches')
    if days_out is None or matches is None:
        return _nan_series(df)
    return days_out / matches.where(matches > 0)


def derive_features(df):
    features = {
        'log_mv_season_end': _log_mv_season_end(df),
        'valuation_momentum_log': _valuation_momentum_log(df),
        'progression_mode_share': _progression_mode_share(df),
        'age_vs_tier_median': _age_vs_tier_median(df),
        'progressive_pass_tier_percentile': _progressive_pass_tier_percentile(df),
        'injury_single_spell_share': _injury_single_spell_share(df),
        'injury_days_per_match': _injury_days_per_match(df),
    }
    return pd.DataFrame(features, index=df.index)