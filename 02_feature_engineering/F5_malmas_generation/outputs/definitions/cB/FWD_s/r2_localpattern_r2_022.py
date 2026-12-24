def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _log_mv_end_z_within_tier_club_tier(df):
    if not _has_columns(df, ['mv_end_eur', 'tier', 'club_tier']):
        return None
    mv = _numeric(df, 'mv_end_eur')
    lg = np.log(mv.where(mv > 0))
    keys = [df['tier'], df['club_tier']]
    grp = lg.groupby(keys)
    sd = grp.transform('std')
    z = (lg - grp.transform('mean')) / sd
    z = z.where(sd > 0)
    return pd.Series(z, index=df.index, name='log_mv_end_z_within_tier_club_tier')


def _xG_per90_z_within_tier(df):
    if not _has_columns(df, ['tier', 'xG per 90']):
        return None
    xg = _numeric(df, 'xG per 90')
    grp = xg.groupby(df['tier'])
    sd = grp.transform('std')
    z = (xg - grp.transform('mean')) / sd
    z = z.where(sd > 0)
    return pd.Series(z, index=df.index, name='xG_per90_z_within_tier')


def _successful_smart_passes_per90(df):
    if not _has_columns(df, ['Smart passes per 90', 'Accurate smart passes, %']):
        return None
    out = _numeric(df, 'Smart passes per 90') * _numeric(df, 'Accurate smart passes, %') / 100
    return pd.Series(out, index=df.index, name='successful_smart_passes_per90')


def _successful_through_passes_per90(df):
    if not _has_columns(df, ['Through passes per 90', 'Accurate through passes, %']):
        return None
    out = _numeric(df, 'Through passes per 90') * _numeric(df, 'Accurate through passes, %') / 100
    return pd.Series(out, index=df.index, name='successful_through_passes_per90')


def _avg_injury_spell_days(df):
    if not _has_columns(df, ['inj_days_out', 'inj_count']):
        return None
    days = _numeric(df, 'inj_days_out')
    count = _numeric(df, 'inj_count')
    out = (days / count).where(count > 0)
    return pd.Series(out, index=df.index, name='avg_injury_spell_days')


def _shots_on_target_per90(df):
    if not _has_columns(df, ['Shots per 90', 'Shots on target, %']):
        return None
    out = _numeric(df, 'Shots per 90') * _numeric(df, 'Shots on target, %') / 100
    return pd.Series(out, index=df.index, name='shots_on_target_per90')


def _defensive_duels_won_per90(df):
    if not _has_columns(df, ['Defensive duels per 90', 'Defensive duels won, %']):
        return None
    out = _numeric(df, 'Defensive duels per 90') * _numeric(df, 'Defensive duels won, %') / 100
    return pd.Series(out, index=df.index, name='defensive_duels_won_per90')


def _age_career_phase(df):
    if not _has_columns(df, ['age']):
        return None
    age = _numeric(df, 'age')
    labels = np.select(
        [age < 23, (age >= 23) & (age <= 28), age > 28],
        ['pre_peak', 'peak', 'post_peak'],
        default=None
    )
    out = pd.Series(labels, index=df.index, dtype=object, name='age_career_phase')
    return out.where(age.notna() & out.notna(), np.nan)


def _height_stature_band(df):
    if not _has_columns(df, ['height']):
        return None
    h = _numeric(df, 'height')
    labels = np.select(
        [h < 175, (h >= 175) & (h <= 185), h > 185],
        ['short', 'average', 'tall'],
        default=None
    )
    out = pd.Series(labels, index=df.index, dtype=object, name='height_stature_band')
    return out.where(h.notna() & out.notna(), np.nan)


def derive_features(df):
    builders = [
        _log_mv_end_z_within_tier_club_tier,
        _xG_per90_z_within_tier,
        _successful_smart_passes_per90,
        _successful_through_passes_per90,
        _avg_injury_spell_days,
        _shots_on_target_per90,
        _defensive_duels_won_per90,
        _age_career_phase,
        _height_stature_band,
    ]
    cols = []
    for build in builders:
        s = build(df)
        if s is not None:
            cols.append(s)
    if not cols:
        return pd.DataFrame(index=df.index)
    return pd.concat(cols, axis=1)


def f(df):
    return derive_features(df)