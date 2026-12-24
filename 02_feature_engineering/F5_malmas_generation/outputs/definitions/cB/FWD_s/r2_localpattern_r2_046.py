def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype='float64')


def _feat_successful_passes_penalty_area(df):
    name = 'successful_passes_to_penalty_area_per90'
    cols = ['Passes to penalty area per 90', 'Accurate passes to penalty area, %']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    a = _numeric(df, cols[0])
    b = _numeric(df, cols[1])
    out = a * b / 100.0
    return out.rename(name)


def _feat_elite_finisher_cluster(df):
    name = 'elite_finisher_cluster_flag'
    cols = ['xG per 90', 'Shots on target, %', 'Goals per 90']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    xg = _numeric(df, cols[0])
    sot = _numeric(df, cols[1])
    gpn = _numeric(df, cols[2])
    cond = (
        (xg >= xg.quantile(0.75))
        & (sot >= sot.quantile(0.75))
        & (gpn >= gpn.quantile(0.75))
    )
    flag = cond.astype('float64')
    null_mask = xg.isna() | sot.isna() | gpn.isna()
    flag = flag.mask(null_mask, np.nan)
    return flag.rename(name)


def _feat_elite_creator_cluster(df):
    name = 'elite_creator_cluster_flag'
    cols = ['Key passes per 90', 'Shot assists per 90']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    kp = _numeric(df, cols[0])
    sa = _numeric(df, cols[1])
    cond = (kp >= kp.quantile(0.9)) & (sa >= sa.quantile(0.75))
    flag = cond.astype('float64')
    null_mask = kp.isna() | sa.isna()
    flag = flag.mask(null_mask, np.nan)
    return flag.rename(name)


def _feat_wide_flank_asymmetry(df):
    name = 'wide_flank_lateral_asymmetry'
    cols = ['Crosses from right flank per 90', 'Crosses from left flank per 90']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    r = _numeric(df, cols[0])
    l = _numeric(df, cols[1])
    denom = r + l
    valid = denom > 0
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    out[valid] = (r[valid] - l[valid]) / denom[valid]
    return out.rename(name)


def _feat_chance_chain_depth(df):
    name = 'chance_chain_depth_ratio'
    cols = ['Second assists per 90', 'Third assists per 90', 'Assists per 90']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    s = _numeric(df, cols[0])
    t = _numeric(df, cols[1])
    a = _numeric(df, cols[2])
    denom = a + s + t
    valid = (denom > 0) & s.notna() & t.notna() & a.notna()
    out = pd.Series(np.nan, index=df.index, dtype='float64')
    out[valid] = (s[valid] + t[valid]) / denom[valid]
    return out.rename(name)


def _feat_long_layoff_flag(df):
    name = 'long_layoff_flag'
    cols = ['inj_max_days']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    d = _numeric(df, cols[0])
    flag = (d >= 60).astype('float64')
    flag = flag.mask(d.isna(), np.nan)
    return flag.rename(name)


def _feat_market_output_gap(df):
    name = 'market_output_gap_within_tier'
    cols = ['mv_end_eur', 'xG per 90', 'xA per 90', 'tier']
    if not _has_columns(df, cols):
        return _nan_series(df, name)
    mv = _numeric(df, 'mv_end_eur')
    xg = _numeric(df, 'xG per 90')
    xa = _numeric(df, 'xA per 90')
    tier = df['tier']

    valid = mv.notna() & xg.notna() & xa.notna() & tier.notna()
    out_val = (xg + xa).where(valid)
    mv_v = mv.where(valid)

    tmp = pd.DataFrame({'tier': tier, 'mv': mv_v, 'out': out_val}, index=df.index)
    group_counts = tmp[valid].groupby('tier')['mv'].transform('count')
    group_counts = group_counts.reindex(df.index)

    mv_rank = tmp.groupby('tier')['mv'].rank(pct=True)
    out_rank = tmp.groupby('tier')['out'].rank(pct=True)

    gap = mv_rank - out_rank
    gap = gap.where(valid & (group_counts >= 2))
    return gap.astype('float64').rename(name)


def derive_features(df):
    parts = [
        _feat_successful_passes_penalty_area(df),
        _feat_elite_finisher_cluster(df),
        _feat_elite_creator_cluster(df),
        _feat_wide_flank_asymmetry(df),
        _feat_chance_chain_depth(df),
        _feat_long_layoff_flag(df),
        _feat_market_output_gap(df),
    ]
    result = pd.concat(parts, axis=1)
    result.index = df.index
    return result