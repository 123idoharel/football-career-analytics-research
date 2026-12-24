def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _def_mv_log_momentum(df):
    if not _has_cols(df, ['mv_end_eur', 'mv_start_eur']):
        return _nan_series(df)
    end = _num(df, 'mv_end_eur')
    start = _num(df, 'mv_start_eur')
    valid = end.notna() & start.notna() & (end > 0) & (start > 0)
    ratio = end.where(valid) / start.where(valid)
    out = np.log(ratio)
    out = out.where(np.isfinite(out))
    return out.astype(float)


def _def_interceptions_tier_z(df):
    if not _has_cols(df, ['tier', 'Interceptions per 90']):
        return _nan_series(df)
    s = _num(df, 'Interceptions per 90')

    def _z(x):
        sd = x.std()
        if not np.isfinite(sd) or sd == 0:
            return x * np.nan
        return (x - x.mean()) / sd

    out = s.groupby(df['tier']).transform(_z)
    out = out.where(s.notna())
    return out.astype(float)


def _def_successful_actions_tier_pct_rank(df):
    if not _has_cols(df, ['tier', 'Successful defensive actions per 90']):
        return _nan_series(df)
    s = _num(df, 'Successful defensive actions per 90')
    out = s.groupby(df['tier']).rank(pct=True)
    out = out.where(s.notna())
    return out.astype(float)


def _def_smart_pass_zero_flag(df):
    if not _has_cols(df, ['Smart passes per 90']):
        return _nan_series(df)
    s = _num(df, 'Smart passes per 90')
    out = (s == 0).astype(float).where(s.notna())
    return out.astype(float)


def _def_fouls_per_defensive_duel(df):
    if not _has_cols(df, ['Fouls per 90', 'Defensive duels per 90']):
        return _nan_series(df)
    f = _num(df, 'Fouls per 90')
    d = _num(df, 'Defensive duels per 90')
    denom = d.where(d > 0)
    out = f / denom
    out = out.where(np.isfinite(out))
    return out.astype(float)


def _def_minutes_availability_ratio(df):
    if not _has_cols(df, ['minutes', 'matches']):
        return _nan_series(df)
    minutes = _num(df, 'minutes')
    matches = _num(df, 'matches')
    denom = (matches * 90).where(matches > 0)
    out = minutes / denom
    out = out.where(np.isfinite(out))
    return out.astype(float)


def _def_high_volume_low_success_flag(df):
    cols = ['Defensive duels per 90', 'Defensive duels won, %']
    if not _has_cols(df, cols):
        return _nan_series(df)
    d = _num(df, cols[0])
    w = _num(df, cols[1])
    mask = d.notna() & w.notna()
    hi = d.quantile(0.75)
    lo = w.quantile(0.25)
    flag = ((d >= hi) & (w <= lo)).astype(float).where(mask)
    return flag.astype(float)


def _def_progressive_runs_upper_tail_flag(df):
    if not _has_cols(df, ['Progressive runs per 90']):
        return _nan_series(df)
    p = _num(df, 'Progressive runs per 90')
    thr = p.quantile(0.95)
    out = (p > thr).astype(float).where(p.notna())
    return out.astype(float)


def build_derived_features(df):
    features = {
        'def_mv_log_momentum': _def_mv_log_momentum,
        'def_interceptions_tier_z': _def_interceptions_tier_z,
        'def_successful_actions_tier_pct_rank': _def_successful_actions_tier_pct_rank,
        'def_smart_pass_zero_flag': _def_smart_pass_zero_flag,
        'def_fouls_per_defensive_duel': _def_fouls_per_defensive_duel,
        'def_minutes_availability_ratio': _def_minutes_availability_ratio,
        'def_high_volume_low_success_flag': _def_high_volume_low_success_flag,
        'def_progressive_runs_upper_tail_flag': _def_progressive_runs_upper_tail_flag,
    }
    out = pd.DataFrame(index=df.index)
    for name, fn in features.items():
        out[name] = fn(df)
    return out