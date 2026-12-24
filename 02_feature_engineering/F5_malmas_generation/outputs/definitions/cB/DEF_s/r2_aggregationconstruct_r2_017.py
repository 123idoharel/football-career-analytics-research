def _z_within_group(values, groups):
    grp = values.groupby(groups)
    mean = grp.transform('mean')
    std = grp.transform('std')
    cnt = grp.transform('count')
    std = std.where(cnt > 1).replace(0, np.nan)
    return (values - mean) / std


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    def has(cols):
        return all(c in df.columns for c in cols)

    def num(c):
        return pd.to_numeric(df[c], errors='coerce')

    # 1. Log market value z-score within club tier
    name = 'log_mv_end_z_within_club_tier'
    if has(['mv_end_eur', 'club_tier']):
        mv = num('mv_end_eur')
        lv = np.log(mv.where(mv > 0))
        out[name] = _z_within_group(lv, df['club_tier'])
    else:
        out[name] = np.nan

    # 2. Offensive duel win percentile rank within tier
    name = 'offensive_duel_win_pct_rank_within_tier'
    if has(['Offensive duels won, %', 'tier']):
        out[name] = num('Offensive duels won, %').groupby(df['tier']).rank(pct=True, na_option='keep')
    else:
        out[name] = np.nan

    # 3. Defensive share of successful actions
    name = 'defensive_share_of_successful_actions'
    if has(['Successful defensive actions per 90', 'Successful attacking actions per 90']):
        d = num('Successful defensive actions per 90')
        a = num('Successful attacking actions per 90')
        total = d + a
        out[name] = d / total.where(total > 0)
    else:
        out[name] = np.nan

    # 4. Yellow cards z-score within club tier
    name = 'yellow_cards_z_within_club_tier'
    if has(['Yellow cards per 90', 'club_tier']):
        out[name] = _z_within_group(num('Yellow cards per 90'), df['club_tier'])
    else:
        out[name] = np.nan

    # 5. Shots blocked z-score within tier
    name = 'shots_blocked_z_within_tier'
    if has(['Shots blocked per 90', 'tier']):
        out[name] = _z_within_group(num('Shots blocked per 90'), df['tier'])
    else:
        out[name] = np.nan

    # 6. Progressive pass accuracy z-score within club tier
    name = 'progressive_pass_accuracy_z_within_club_tier'
    if has(['Accurate progressive passes, %', 'club_tier']):
        out[name] = _z_within_group(num('Accurate progressive passes, %'), df['club_tier'])
    else:
        out[name] = np.nan

    # 7. Minutes per year of age
    name = 'minutes_per_year_of_age'
    if has(['minutes', 'age']):
        age = num('age')
        out[name] = num('minutes') / age.where(age > 0)
    else:
        out[name] = np.nan

    # 8. Passes per 90 z-score within tier
    name = 'passes_per_90_z_within_tier'
    if has(['Passes per 90', 'tier']):
        out[name] = _z_within_group(num('Passes per 90'), df['tier'])
    else:
        out[name] = np.nan

    # 9. Aerial minus ground duel win gap
    name = 'aerial_minus_ground_duel_win_gap'
    if has(['Aerial duels won, %', 'Defensive duels won, %']):
        out[name] = num('Aerial duels won, %') - num('Defensive duels won, %')
    else:
        out[name] = np.nan

    return out