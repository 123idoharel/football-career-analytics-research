def _norm(name):
    return ''.join(ch for ch in str(name).lower() if ch.isalnum())


def _resolve(df, candidates):
    for cand in candidates:
        if cand in df.columns:
            return cand
    norm_map = {}
    for c in df.columns:
        norm_map.setdefault(_norm(c), c)
    for cand in candidates:
        hit = norm_map.get(_norm(cand))
        if hit is not None:
            return hit
    return None


def _num(df, candidates):
    col = _resolve(df, candidates)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype='float64')
    return pd.to_numeric(df[col], errors='coerce').astype('float64')


def _key(df, candidates):
    col = _resolve(df, candidates)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype='object')
    return df[col]


def _group_z(values, keys):
    grp = values.groupby(keys)
    sd = grp.transform('std')
    z = (values - grp.transform('mean')) / sd
    return z.where(sd > 0)


def _band(values, low_edge, high_edge, labels):
    out = pd.Series(np.nan, index=values.index, dtype='object')
    valid = values.notna()
    out[valid & (values < low_edge)] = labels[0]
    out[valid & (values >= low_edge) & (values <= high_edge)] = labels[1]
    out[valid & (values > high_edge)] = labels[2]
    return out


def f(df):
    result = pd.DataFrame(index=df.index)

    mv = _num(df, ['mv_end_eur'])
    log_mv = np.log(mv.where(mv > 0))
    tier = _key(df, ['tier'])
    club_tier = _key(df, ['club_tier'])
    result['log_mv_end_z_within_tier_club_tier'] = _group_z(log_mv, [tier, club_tier])

    xg = _num(df, ['xG per 90'])
    result['xG_per90_z_within_tier'] = _group_z(xg, tier)

    result['successful_smart_passes_per90'] = (
        _num(df, ['Smart passes per 90']) * _num(df, ['Accurate smart passes, %']) / 100
    )
    result['successful_through_passes_per90'] = (
        _num(df, ['Through passes per 90']) * _num(df, ['Accurate through passes, %']) / 100
    )

    days = _num(df, ['inj_days_out'])
    count = _num(df, ['inj_count'])
    result['avg_injury_spell_days'] = (days / count).where(count > 0)

    result['shots_on_target_per90'] = (
        _num(df, ['Shots per 90']) * _num(df, ['Shots on target, %']) / 100
    )
    result['defensive_duels_won_per90'] = (
        _num(df, ['Defensive duels per 90']) * _num(df, ['Defensive duels won, %']) / 100
    )

    age = _num(df, ['age'])
    result['age_career_phase'] = _band(age, 23, 28, ['pre_peak', 'peak', 'post_peak'])

    height = _num(df, ['height'])
    result['height_stature_band'] = _band(height, 175, 185, ['short', 'average', 'tall'])

    return result