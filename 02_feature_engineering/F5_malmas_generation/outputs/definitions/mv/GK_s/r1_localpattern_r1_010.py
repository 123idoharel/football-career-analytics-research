def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _group_zscore(values, keys):
    grp = values.groupby(keys)
    mean = grp.transform('mean')
    std = grp.transform('std').replace(0, np.nan)
    z = (values - mean) / std
    return z.where(values.notna() & keys.notna())


def _group_pct_rank(values, keys):
    ranked = values.groupby(keys).rank(pct=True)
    return ranked.where(values.notna() & keys.notna())


def _group_top_quartile_flag(values, keys):
    q75 = values.groupby(keys).transform(lambda s: s.quantile(0.75))
    flag = (values > q75).astype(float)
    return flag.where(values.notna() & keys.notna())


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_season_log_change_tier_zscore
    name = 'mv_season_log_change_tier_zscore'
    req = ['mv_season_end_eur', 'mv_season_start_eur', 'tier']
    if _has_columns(df, req):
        end = _numeric(df, 'mv_season_end_eur')
        start = _numeric(df, 'mv_season_start_eur')
        valid = (end > 0) & (start > 0)
        ratio = end.where(valid) / start.where(valid)
        lc = np.log(ratio)
        out[name] = _group_zscore(lc, df['tier'])
    else:
        out[name] = np.nan

    # 2. exits_percentile_within_club_tier
    name = 'exits_percentile_within_club_tier'
    req = ['Exits per 90', 'club_tier']
    if _has_columns(df, req):
        vals = _numeric(df, 'Exits per 90')
        out[name] = _group_pct_rank(vals, df['club_tier'])
    else:
        out[name] = np.nan

    # 3. aerial_duels_won_per_90
    name = 'aerial_duels_won_per_90'
    req = ['Aerial duels per 90', 'Aerial duels won, %']
    if _has_columns(df, req):
        per90 = _numeric(df, 'Aerial duels per 90')
        pct = _numeric(df, 'Aerial duels won, %')
        out[name] = per90 * pct / 100
    else:
        out[name] = np.nan

    # 4. shots_against_tier_percentile
    name = 'shots_against_tier_percentile'
    req = ['Shots against per 90', 'tier']
    if _has_columns(df, req):
        vals = _numeric(df, 'Shots against per 90')
        out[name] = _group_pct_rank(vals, df['tier'])
    else:
        out[name] = np.nan

    # 5. save_rate_tier_top_quartile_flag
    name = 'save_rate_tier_top_quartile_flag'
    req = ['Save rate, %', 'tier']
    if _has_columns(df, req):
        vals = _numeric(df, 'Save rate, %')
        out[name] = _group_top_quartile_flag(vals, df['tier'])
    else:
        out[name] = np.nan

    # 6. long_pass_length_tier_zscore
    name = 'long_pass_length_tier_zscore'
    req = ['Average long pass length, m', 'tier']
    if _has_columns(df, req):
        vals = _numeric(df, 'Average long pass length, m')
        out[name] = _group_zscore(vals, df['tier'])
    else:
        out[name] = np.nan

    # 7. defensive_actions_percentile_within_club_tier
    name = 'defensive_actions_percentile_within_club_tier'
    req = ['Successful defensive actions per 90', 'club_tier']
    if _has_columns(df, req):
        vals = _numeric(df, 'Successful defensive actions per 90')
        out[name] = _group_pct_rank(vals, df['club_tier'])
    else:
        out[name] = np.nan

    return out