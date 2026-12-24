def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _completed_per90(df, volume_col, pct_col):
    return _numeric(df, volume_col) * _numeric(df, pct_col) / 100


def _pct_rank_within_group(values, groups):
    result = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & groups.notna()
    if not valid.any():
        return result
    v = values[valid]
    g = groups[valid]
    counts = v.groupby(g).transform('count')
    ranks = v.groupby(g).rank(pct=True)
    result.loc[valid] = ranks.where(counts > 1)
    return result


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _sf_successful_through_passes(df):
    tmp = _completed_per90(df, 'Through passes per 90', 'Accurate through passes, %')
    return _pct_rank_within_group(tmp, df['club_tier'])


def _sf_successful_dribbles(df):
    tmp = _completed_per90(df, 'Dribbles per 90', 'Successful dribbles, %')
    return _pct_rank_within_group(tmp, df['club_tier'])


def _sf_aerial_duels_won(df):
    tmp = _completed_per90(df, 'Aerial duels per 90', 'Aerial duels won, %')
    return _pct_rank_within_group(tmp, df['club_tier'])


def _sf_offensive_duels_won(df):
    tmp = _completed_per90(df, 'Offensive duels per 90', 'Offensive duels won, %')
    return _pct_rank_within_group(tmp, df['club_tier'])


def _sf_goals_per_box_touch(df):
    return _safe_ratio(_numeric(df, 'Goals per 90'), _numeric(df, 'Touches in box per 90'))


def _sf_defensive_duels_won(df):
    tmp = _completed_per90(df, 'Defensive duels per 90', 'Defensive duels won, %')
    return _pct_rank_within_group(tmp, df['tier'])


def _sf_minutes_per_available_match_share(df):
    slots = _numeric(df, 'matches') * 90
    return _safe_ratio(_numeric(df, 'minutes'), slots)


def _sf_avg_injury_spell_days(df):
    return _safe_ratio(_numeric(df, 'inj_days_out'), _numeric(df, 'inj_count'))


def derive_features(df):
    specs = [
        ('successful_through_passes_per90_pct_rank_within_club_tier',
         ['club_tier', 'Through passes per 90', 'Accurate through passes, %'],
         _sf_successful_through_passes),
        ('successful_dribbles_per90_pct_rank_within_club_tier',
         ['club_tier', 'Dribbles per 90', 'Successful dribbles, %'],
         _sf_successful_dribbles),
        ('aerial_duels_won_per90_pct_rank_within_club_tier',
         ['club_tier', 'Aerial duels per 90', 'Aerial duels won, %'],
         _sf_aerial_duels_won),
        ('offensive_duels_won_per90_pct_rank_within_club_tier',
         ['club_tier', 'Offensive duels per 90', 'Offensive duels won, %'],
         _sf_offensive_duels_won),
        ('goals_per_box_touch',
         ['Goals per 90', 'Touches in box per 90'],
         _sf_goals_per_box_touch),
        ('defensive_duels_won_per90_pct_rank_within_tier',
         ['tier', 'Defensive duels per 90', 'Defensive duels won, %'],
         _sf_defensive_duels_won),
        ('minutes_per_available_match_share',
         ['minutes', 'matches'],
         _sf_minutes_per_available_match_share),
        ('avg_injury_spell_days',
         ['inj_days_out', 'inj_count'],
         _sf_avg_injury_spell_days),
    ]

    out = pd.DataFrame(index=df.index)
    for name, required, func in specs:
        missing = [c for c in required if c not in df.columns]
        if missing:
            out[name] = np.nan
        else:
            out[name] = func(df).reindex(df.index).astype(float)
    return out