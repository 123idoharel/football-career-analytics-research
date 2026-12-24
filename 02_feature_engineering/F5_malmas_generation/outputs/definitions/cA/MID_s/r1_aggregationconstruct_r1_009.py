def _num(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _group_demean(values, groups):
    return values - values.groupby(groups).transform('mean')


def _group_zscore(values, groups):
    grp = values.groupby(groups)
    mean = grp.transform('mean')
    std = grp.transform('std')
    std = std.where(std > 0)
    return (values - mean) / std


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    def has(cols):
        return all(c in df.columns for c in cols)

    # 1. Aerial duel win rate relative to tier
    if has(['tier', 'Aerial duels won, %']):
        aerial = _num(df, 'Aerial duels won, %')
        out['aerial_duel_win_rate_vs_tier'] = _group_demean(aerial, df['tier'])

    # 2. Dribble success z-score within tier (only players who attempt dribbles)
    if has(['tier', 'Successful dribbles, %', 'Dribbles per 90']):
        mask = _num(df, 'Dribbles per 90') > 0
        x = _num(df, 'Successful dribbles, %').where(mask)
        out['dribble_success_zscore_within_tier'] = _group_zscore(x, df['tier'])

    # 3. Key pass z-score within club tier
    if has(['club_tier', 'Key passes per 90']):
        out['key_pass_zscore_within_club_tier'] = _group_zscore(
            _num(df, 'Key passes per 90'), df['club_tier'])

    # 4. Progressive run z-score within tier
    if has(['tier', 'Progressive runs per 90']):
        out['progressive_run_zscore_within_tier'] = _group_zscore(
            _num(df, 'Progressive runs per 90'), df['tier'])

    # 5. Successful defensive actions volume vs club tier
    if has(['club_tier', 'Successful defensive actions per 90']):
        out['defensive_action_volume_vs_club_tier'] = _group_demean(
            _num(df, 'Successful defensive actions per 90'), df['club_tier'])

    # 6. Minutes z-score within tier
    if has(['tier', 'minutes']):
        out['minutes_zscore_within_tier'] = _group_zscore(
            _num(df, 'minutes'), df['tier'])

    # 7. Cross accuracy vs tier (only players who attempt crosses)
    if has(['tier', 'Accurate crosses, %', 'Crosses per 90']):
        mask = _num(df, 'Crosses per 90') > 0
        x = _num(df, 'Accurate crosses, %').where(mask)
        out['cross_accuracy_vs_tier'] = _group_demean(x, df['tier'])

    # 8. Through pass accuracy z-score within tier (only players who attempt them)
    if has(['tier', 'Accurate through passes, %', 'Through passes per 90']):
        mask = _num(df, 'Through passes per 90') > 0
        x = _num(df, 'Accurate through passes, %').where(mask)
        out['through_pass_accuracy_zscore_within_tier'] = _group_zscore(x, df['tier'])

    # 9. Log start valuation z-score within club tier
    if has(['club_tier', 'mv_start_eur']):
        mv = _num(df, 'mv_start_eur')
        mv = mv.where(mv > 0)
        log_mv = np.log(mv)
        out['log_start_valuation_zscore_within_club_tier'] = _group_zscore(
            log_mv, df['club_tier'])

    return out