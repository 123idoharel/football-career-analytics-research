def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _box_pass_completion_vs_volume_decile_residual(df):
    vol_col = 'Passes to penalty area per 90'
    comp_col = 'Accurate passes to penalty area, %'
    if vol_col not in df.columns or comp_col not in df.columns:
        return _nan_series(df)

    vol = _numeric_col(df, vol_col)
    comp = _numeric_col(df, comp_col)

    ranked = vol.rank(method='first')
    n_valid = ranked.notna().sum()
    if n_valid < 10:
        return _nan_series(df)

    try:
        deciles = pd.qcut(ranked, 10, labels=False)
    except ValueError:
        return _nan_series(df)

    cell_med = comp.groupby(deciles).transform('median')
    result = comp - cell_med
    result = result.where(vol.notna() & comp.notna() & deciles.notna())
    return result.astype('float64')


def _finishing_over_xg_residual(df):
    g_col = 'Goals per 90'
    x_col = 'xG per 90'
    if g_col not in df.columns or x_col not in df.columns:
        return _nan_series(df)

    goals = _numeric_col(df, g_col)
    xg = _numeric_col(df, x_col)
    return (goals - xg).astype('float64')


def _flank_crossing_imbalance(df):
    l_col = 'Crosses from left flank per 90'
    r_col = 'Crosses from right flank per 90'
    if l_col not in df.columns or r_col not in df.columns:
        return _nan_series(df)

    left = _numeric_col(df, l_col)
    right = _numeric_col(df, r_col)
    total = left + right
    result = (left - right) / total.where(total > 0)
    return result.astype('float64')


def _shots_per_box_touch(df):
    s_col = 'Shots per 90'
    t_col = 'Touches in box per 90'
    if s_col not in df.columns or t_col not in df.columns:
        return _nan_series(df)

    shots = _numeric_col(df, s_col)
    touches = _numeric_col(df, t_col)
    result = shots / touches.where(touches > 0)
    return result.astype('float64')


def _deep_cross_share(df):
    d_col = 'Deep completed crosses per 90'
    c_col = 'Crosses per 90'
    if d_col not in df.columns or c_col not in df.columns:
        return _nan_series(df)

    deep = _numeric_col(df, d_col)
    crosses = _numeric_col(df, c_col)
    result = deep / crosses.where(crosses > 0)
    return result.astype('float64')


def _interception_share_of_defensive_actions(df):
    i_col = 'Interceptions per 90'
    s_col = 'Successful defensive actions per 90'
    if i_col not in df.columns or s_col not in df.columns:
        return _nan_series(df)

    inter = _numeric_col(df, i_col)
    sda = _numeric_col(df, s_col)
    result = inter / sda.where(sda > 0)
    return result.astype('float64')


def _offensive_minus_defensive_duel_win_gap(df):
    o_col = 'Offensive duels won, %'
    d_col = 'Defensive duels won, %'
    if o_col not in df.columns or d_col not in df.columns:
        return _nan_series(df)

    off = _numeric_col(df, o_col)
    dfn = _numeric_col(df, d_col)
    return (off - dfn).astype('float64')


def _aerial_volume_percentile_within_club_tier(df):
    a_col = 'Aerial duels per 90'
    tier_col = 'club_tier'
    if a_col not in df.columns or tier_col not in df.columns:
        return _nan_series(df)

    aerial = _numeric_col(df, a_col)
    tiers = df[tier_col]
    pct = aerial.groupby(tiers).rank(pct=True)
    result = pct.where(aerial.notna())
    return result.astype('float64')


def derive_features(df):
    feature_funcs = {
        'box_pass_completion_vs_volume_decile_residual': _box_pass_completion_vs_volume_decile_residual,
        'finishing_over_xg_residual': _finishing_over_xg_residual,
        'flank_crossing_imbalance': _flank_crossing_imbalance,
        'shots_per_box_touch': _shots_per_box_touch,
        'deep_cross_share': _deep_cross_share,
        'interception_share_of_defensive_actions': _interception_share_of_defensive_actions,
        'offensive_minus_defensive_duel_win_gap': _offensive_minus_defensive_duel_win_gap,
        'aerial_volume_percentile_within_club_tier': _aerial_volume_percentile_within_club_tier,
    }

    out = pd.DataFrame(index=df.index)
    for name, func in feature_funcs.items():
        out[name] = func(df)
    return out