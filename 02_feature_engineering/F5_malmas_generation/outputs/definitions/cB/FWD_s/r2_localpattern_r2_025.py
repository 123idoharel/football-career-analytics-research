def _col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _cat_col(df, col):
    if col in df.columns:
        return df[col]
    return pd.Series(np.nan, index=df.index, dtype='object')


def _group_z(values, keys):
    grp = values.groupby(keys)
    sd = grp.transform('std')
    z = (values - grp.transform('mean')) / sd
    return z.where(sd > 0)


def _band(values, edges, labels):
    out = pd.Series(np.nan, index=values.index, dtype='object')
    valid = values.notna()
    out.loc[valid & (values < edges[0])] = labels[0]
    out.loc[valid & (values >= edges[0]) & (values <= edges[1])] = labels[1]
    out.loc[valid & (values > edges[1])] = labels[2]
    return out


def _derive_all(df):
    out = {}

    mv = _col(df, 'mv_end_eur')
    lg = np.log(mv.where(mv > 0))
    tier = _cat_col(df, 'tier')
    club_tier = _cat_col(df, 'club_tier')
    out[0] = _group_z(lg, [tier, club_tier])

    xg = _col(df, 'xG per 90')
    out[1] = _group_z(xg, tier)

    out[2] = _col(df, 'Smart passes per 90') * _col(df, 'Accurate smart passes, %') / 100
    out[3] = _col(df, 'Through passes per 90') * _col(df, 'Accurate through passes, %') / 100

    days = _col(df, 'inj_days_out')
    count = _col(df, 'inj_count')
    out[4] = (days / count).where(count > 0)

    out[5] = _col(df, 'Shots per 90') * _col(df, 'Shots on target, %') / 100
    out[6] = _col(df, 'Defensive duels per 90') * _col(df, 'Defensive duels won, %') / 100

    age = _col(df, 'age')
    out[7] = _band(age, (23, 28), ['pre_peak', 'peak', 'post_peak'])

    height = _col(df, 'height')
    out[8] = _band(height, (175, 185), ['short', 'average', 'tall'])

    return out


def f(df):
    values = _derive_all(df)
    names = [
        'log_mv_end_z_within_tier_club_tier',
        'xG_per90_z_within_tier',
        'successful_smart_passes_per90',
        'successful_through_passes_per90',
        'avg_injury_spell_days',
        'shots_on_target_per90',
        'defensive_duels_won_per90',
        'age_career_phase',
        'height_stature_band',
    ]
    result = pd.DataFrame(index=df.index)
    for i, name in enumerate(names):
        s = values[i]
        result[name] = pd.Series(s, index=df.index)
    return result