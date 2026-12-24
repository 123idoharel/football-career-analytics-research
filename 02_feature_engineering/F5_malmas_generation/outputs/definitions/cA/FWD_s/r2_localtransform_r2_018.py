def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _group_zscore(vals, keys):
    grp_mean = vals.groupby(keys).transform('mean')
    grp_std = vals.groupby(keys).transform('std')
    return (vals - grp_mean) / grp_std.where(grp_std > 0)


def _safe_ratio(num, den):
    den_pos = den.where(den > 0)
    return num / den_pos


def _group_pct_rank(vals, keys):
    return vals.groupby(keys).rank(pct=True)


def _group_outlier_flag(vals, keys, q=0.95):
    p = vals.groupby(keys).transform(lambda s: s.quantile(q))
    flag = (vals > p).astype(float)
    return flag.where(vals.notna() & p.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    tier = df['tier'] if 'tier' in df.columns else None
    club_tier = df['club_tier'] if 'club_tier' in df.columns else None

    # offensive_duel_win_zscore_within_tier
    off_duel = _numeric_col(df, 'Offensive duels won, %')
    if off_duel is not None and tier is not None:
        out['offensive_duel_win_zscore_within_tier'] = _group_zscore(off_duel, tier)
    else:
        out['offensive_duel_win_zscore_within_tier'] = _nan_series(df)

    # shot_assist_dependence
    sa = _numeric_col(df, 'Shot assists per 90')
    sh = _numeric_col(df, 'Shots per 90')
    if sa is not None and sh is not None:
        out['shot_assist_dependence'] = _safe_ratio(sa, sh)
    else:
        out['shot_assist_dependence'] = _nan_series(df)

    # open_play_goal_share
    goals = _numeric_col(df, 'Goals per 90')
    np_goals = _numeric_col(df, 'Non-penalty goals per 90')
    if goals is not None and np_goals is not None:
        out['open_play_goal_share'] = _safe_ratio(np_goals, goals)
    else:
        out['open_play_goal_share'] = _nan_series(df)

    # long_pass_share
    long_p = _numeric_col(df, 'Long passes per 90')
    passes = _numeric_col(df, 'Passes per 90')
    if long_p is not None and passes is not None:
        out['long_pass_share'] = _safe_ratio(long_p, passes)
    else:
        out['long_pass_share'] = _nan_series(df)

    # key_pass_pct_rank_within_tier
    key_p = _numeric_col(df, 'Key passes per 90')
    if key_p is not None and tier is not None:
        out['key_pass_pct_rank_within_tier'] = _group_pct_rank(key_p, tier)
    else:
        out['key_pass_pct_rank_within_tier'] = _nan_series(df)

    # dribble_success_zscore_within_club_tier
    dribble = _numeric_col(df, 'Successful dribbles, %')
    if dribble is not None and club_tier is not None:
        out['dribble_success_zscore_within_club_tier'] = _group_zscore(dribble, club_tier)
    else:
        out['dribble_success_zscore_within_club_tier'] = _nan_series(df)

    # aerial_success_zscore_within_club_tier
    aerial = _numeric_col(df, 'Aerial duels won, %')
    if aerial is not None and club_tier is not None:
        out['aerial_success_zscore_within_club_tier'] = _group_zscore(aerial, club_tier)
    else:
        out['aerial_success_zscore_within_club_tier'] = _nan_series(df)

    # minutes_pct_rank_within_tier
    minutes = _numeric_col(df, 'minutes')
    if minutes is not None and tier is not None:
        out['minutes_pct_rank_within_tier'] = _group_pct_rank(minutes, tier)
    else:
        out['minutes_pct_rank_within_tier'] = _nan_series(df)

    # log1p_through_passes_per90
    through = _numeric_col(df, 'Through passes per 90')
    if through is not None:
        out['log1p_through_passes_per90'] = np.log1p(through.where(through >= 0))
    else:
        out['log1p_through_passes_per90'] = _nan_series(df)

    # elite_scorer_outlier_flag
    if goals is not None and tier is not None:
        out['elite_scorer_outlier_flag'] = _group_outlier_flag(goals, tier)
    else:
        out['elite_scorer_outlier_flag'] = _nan_series(df)

    # shots_on_target_per_90
    sot_pct = _numeric_col(df, 'Shots on target, %')
    if sh is not None and sot_pct is not None:
        out['shots_on_target_per_90'] = sh * sot_pct / 100
    else:
        out['shots_on_target_per_90'] = _nan_series(df)

    return out