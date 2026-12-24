def _col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors='coerce').reindex(df.index)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _zscore_by_group(vals, keys):
    grp_mean = vals.groupby(keys).transform('mean')
    grp_std = vals.groupby(keys).transform('std')
    valid_std = grp_std.where(grp_std > 0)
    return ((vals - grp_mean) / valid_std).astype(float)


def _ratio(num, den):
    den_clean = den.where(den > 0)
    return (num / den_clean).astype(float)


def _pct_rank_by_group(vals, keys):
    return vals.groupby(keys).rank(pct=True).astype(float)


def _outlier_flag_by_group(vals, keys, q=0.95):
    thresh = vals.groupby(keys).transform(lambda s: s.quantile(q))
    flag = (vals > thresh).astype(float)
    return flag.where(vals.notna() & thresh.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    tier = df['tier'].reindex(df.index) if 'tier' in df.columns else None
    club_tier = df['club_tier'].reindex(df.index) if 'club_tier' in df.columns else None

    off_duel = _col(df, 'Offensive duels won, %')
    sa = _col(df, 'Shot assists per 90')
    shots = _col(df, 'Shots per 90')
    goals = _col(df, 'Goals per 90')
    np_goals = _col(df, 'Non-penalty goals per 90')
    long_p = _col(df, 'Long passes per 90')
    passes = _col(df, 'Passes per 90')
    key_p = _col(df, 'Key passes per 90')
    dribble = _col(df, 'Successful dribbles, %')
    aerial = _col(df, 'Aerial duels won, %')
    minutes = _col(df, 'minutes')
    through = _col(df, 'Through passes per 90')
    sot_pct = _col(df, 'Shots on target, %')

    out['offensive_duel_win_zscore_within_tier'] = (
        _zscore_by_group(off_duel, tier)
        if off_duel is not None and tier is not None else _nan_series(df)
    )

    out['shot_assist_dependence'] = (
        _ratio(sa, shots)
        if sa is not None and shots is not None else _nan_series(df)
    )

    out['open_play_goal_share'] = (
        _ratio(np_goals, goals)
        if np_goals is not None and goals is not None else _nan_series(df)
    )

    out['long_pass_share'] = (
        _ratio(long_p, passes)
        if long_p is not None and passes is not None else _nan_series(df)
    )

    out['key_pass_pct_rank_within_tier'] = (
        _pct_rank_by_group(key_p, tier)
        if key_p is not None and tier is not None else _nan_series(df)
    )

    out['dribble_success_zscore_within_club_tier'] = (
        _zscore_by_group(dribble, club_tier)
        if dribble is not None and club_tier is not None else _nan_series(df)
    )

    out['aerial_success_zscore_within_club_tier'] = (
        _zscore_by_group(aerial, club_tier)
        if aerial is not None and club_tier is not None else _nan_series(df)
    )

    out['minutes_pct_rank_within_tier'] = (
        _pct_rank_by_group(minutes, tier)
        if minutes is not None and tier is not None else _nan_series(df)
    )

    out['log1p_through_passes_per90'] = (
        np.log1p(through.where(through >= 0)).astype(float)
        if through is not None else _nan_series(df)
    )

    out['elite_scorer_outlier_flag'] = (
        _outlier_flag_by_group(goals, tier)
        if goals is not None and tier is not None else _nan_series(df)
    )

    out['shots_on_target_per_90'] = (
        (shots * sot_pct / 100).astype(float)
        if shots is not None and sot_pct is not None else _nan_series(df)
    )

    return out