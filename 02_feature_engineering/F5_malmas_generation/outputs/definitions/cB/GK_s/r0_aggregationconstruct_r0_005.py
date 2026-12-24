def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _safe_ratio(num, den):
    den_valid = den.where(den > 0)
    return num / den_valid


def _group_transform(values, keys, func):
    return values.groupby(keys).transform(func)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # save_rate_dev_from_tier_mean
    name = 'save_rate_dev_from_tier_mean'
    cols = ['tier', 'Save rate, %']
    if _has_columns(df, cols):
        save = _numeric(df, 'Save rate, %')
        tier_mean = _group_transform(save, df['tier'], 'mean')
        out[name] = save - tier_mean
    else:
        out[name] = np.nan

    # prevented_goals_rate_per_xga
    name = 'prevented_goals_rate_per_xga'
    cols = ['Prevented goals per 90', 'xG against per 90']
    if _has_columns(df, cols):
        prev = _numeric(df, 'Prevented goals per 90')
        xga = _numeric(df, 'xG against per 90')
        out[name] = _safe_ratio(prev, xga.where(xga > 0))
    else:
        out[name] = np.nan

    # log_mv_end_dev_from_tier_median
    name = 'log_mv_end_dev_from_tier_median'
    cols = ['tier', 'mv_end_eur']
    if _has_columns(df, cols):
        mv = _numeric(df, 'mv_end_eur')
        log_mv = np.log(mv.where(mv > 0))
        tier_median = _group_transform(log_mv, df['tier'], 'median')
        out[name] = log_mv - tier_median
    else:
        out[name] = np.nan

    # exits_per_90_z_within_club_tier
    name = 'exits_per_90_z_within_club_tier'
    cols = ['club_tier', 'Exits per 90']
    if _has_columns(df, cols):
        exits = _numeric(df, 'Exits per 90')
        grp_mean = _group_transform(exits, df['club_tier'], 'mean')
        grp_std = _group_transform(exits, df['club_tier'], 'std')
        grp_std = grp_std.where(grp_std != 0)
        out[name] = (exits - grp_mean) / grp_std
    else:
        out[name] = np.nan

    # mv_season_growth_ratio
    name = 'mv_season_growth_ratio'
    cols = ['mv_start_eur', 'mv_end_eur']
    if _has_columns(df, cols):
        mv_start = _numeric(df, 'mv_start_eur')
        mv_end = _numeric(df, 'mv_end_eur')
        out[name] = _safe_ratio(mv_end, mv_start) - 1
    else:
        out[name] = np.nan

    # conceded_goals_dev_from_tier_mean
    name = 'conceded_goals_dev_from_tier_mean'
    cols = ['tier', 'Conceded goals per 90']
    if _has_columns(df, cols):
        conceded = _numeric(df, 'Conceded goals per 90')
        tier_mean = _group_transform(conceded, df['tier'], 'mean')
        out[name] = conceded - tier_mean
    else:
        out[name] = np.nan

    # long_pass_share_of_passes
    name = 'long_pass_share_of_passes'
    cols = ['Long passes per 90', 'Passes per 90']
    if _has_columns(df, cols):
        long_p = _numeric(df, 'Long passes per 90')
        passes = _numeric(df, 'Passes per 90')
        out[name] = _safe_ratio(long_p, passes)
    else:
        out[name] = np.nan

    # shots_against_dev_within_club_tier
    name = 'shots_against_dev_within_club_tier'
    cols = ['club_tier', 'Shots against per 90']
    if _has_columns(df, cols):
        shots = _numeric(df, 'Shots against per 90')
        grp_mean = _group_transform(shots, df['club_tier'], 'mean')
        out[name] = shots - grp_mean
    else:
        out[name] = np.nan

    # minutes_per_appearance
    name = 'minutes_per_appearance'
    cols = ['minutes', 'matches']
    if _has_columns(df, cols):
        minutes = _numeric(df, 'minutes')
        matches = _numeric(df, 'matches')
        out[name] = _safe_ratio(minutes, matches)
    else:
        out[name] = np.nan

    # injury_days_per_appearance
    name = 'injury_days_per_appearance'
    cols = ['inj_days_out', 'matches']
    if _has_columns(df, cols):
        inj = _numeric(df, 'inj_days_out')
        matches = _numeric(df, 'matches')
        out[name] = _safe_ratio(inj, matches)
    else:
        out[name] = np.nan

    return out