def _check_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    return len(missing) == 0


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _def_ball_playing_mode_flag(df):
    col = 'Smart passes per 90'
    name = 'def_ball_playing_mode_flag'
    if not _check_columns(df, [col]):
        return _nan_series(df, name)
    s = pd.to_numeric(df[col], errors='coerce')
    out = s.gt(0).astype(float).where(s.notna())
    return out.rename(name)


def _def_risky_progressor_flag(df):
    c1 = 'Progressive passes per 90'
    c2 = 'Accurate progressive passes, %'
    name = 'def_risky_progressor_flag'
    if not _check_columns(df, [c1, c2]):
        return _nan_series(df, name)
    a = pd.to_numeric(df[c1], errors='coerce')
    b = pd.to_numeric(df[c2], errors='coerce')
    cond = (a >= a.quantile(0.75)) & (b < b.quantile(0.25))
    out = cond.astype(float).where(a.notna() & b.notna())
    return out.rename(name)


def _def_flank_asymmetry_index(df):
    c1 = 'Crosses from left flank per 90'
    c2 = 'Crosses from right flank per 90'
    name = 'def_flank_asymmetry_index'
    if not _check_columns(df, [c1, c2]):
        return _nan_series(df, name)
    l = pd.to_numeric(df[c1], errors='coerce')
    r = pd.to_numeric(df[c2], errors='coerce')
    den = l + r
    safe_den = den.where(den > 0)
    out = (l - r) / safe_den
    return out.astype(float).rename(name)


def _def_sliding_tackle_share(df):
    c1 = 'Sliding tackles per 90'
    c2 = 'Defensive duels per 90'
    name = 'def_sliding_tackle_share'
    if not _check_columns(df, [c1, c2]):
        return _nan_series(df, name)
    num = pd.to_numeric(df[c1], errors='coerce')
    den = pd.to_numeric(df[c2], errors='coerce')
    safe_den = den.where(den > 0)
    out = num / safe_den
    return out.astype(float).rename(name)


def _def_dual_high_workload_flag(df):
    c1 = 'Interceptions per 90'
    c2 = 'Defensive duels per 90'
    name = 'def_dual_high_workload_flag'
    if not _check_columns(df, [c1, c2]):
        return _nan_series(df, name)
    a = pd.to_numeric(df[c1], errors='coerce')
    b = pd.to_numeric(df[c2], errors='coerce')
    cond = (a >= a.quantile(0.75)) & (b >= b.quantile(0.75))
    out = cond.astype(float).where(a.notna() & b.notna())
    return out.rename(name)


def _def_aerial_dominance_flag(df):
    c1 = 'Aerial duels per 90'
    c2 = 'Aerial duels won, %'
    name = 'def_aerial_dominance_flag'
    if not _check_columns(df, [c1, c2]):
        return _nan_series(df, name)
    a = pd.to_numeric(df[c1], errors='coerce')
    b = pd.to_numeric(df[c2], errors='coerce')
    cond = (a >= a.quantile(0.75)) & (b >= b.quantile(0.75))
    out = cond.astype(float).where(a.notna() & b.notna())
    return out.rename(name)


def _def_offensive_duel_low_sample_flag(df):
    c1 = 'Offensive duels per 90'
    name = 'def_offensive_duel_low_sample_flag'
    if not _check_columns(df, [c1]):
        return _nan_series(df, name)
    a = pd.to_numeric(df[c1], errors='coerce')
    out = (a < a.quantile(0.05)).astype(float).where(a.notna())
    return out.rename(name)


def _def_box_delivery_quality_tail(df):
    c1 = 'Passes to penalty area per 90'
    c2 = 'Accurate passes to penalty area, %'
    name = 'def_box_delivery_quality_tail'
    if not _check_columns(df, [c1, c2]):
        return _nan_series(df, name)
    a = pd.to_numeric(df[c1], errors='coerce')
    b = pd.to_numeric(df[c2], errors='coerce')
    cond = (a >= a.quantile(0.75)) & (b >= b.quantile(0.75))
    out = cond.astype(float).where(a.notna() & b.notna())
    return out.rename(name)


def derive_def_features(df):
    builders = [
        _def_ball_playing_mode_flag,
        _def_risky_progressor_flag,
        _def_flank_asymmetry_index,
        _def_sliding_tackle_share,
        _def_dual_high_workload_flag,
        _def_aerial_dominance_flag,
        _def_offensive_duel_low_sample_flag,
        _def_box_delivery_quality_tail,
    ]
    parts = [b(df) for b in builders]
    result = pd.concat(parts, axis=1)
    result.index = df.index
    return result