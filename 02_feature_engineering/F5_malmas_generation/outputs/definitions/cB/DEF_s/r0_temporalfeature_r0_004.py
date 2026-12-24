def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _clean_inf(s):
    return s.replace([np.inf, -np.inf], np.nan)


def _mv_growth_ratio_season(df):
    start = _num(df, 'mv_start_eur')
    end = _num(df, 'mv_end_eur')
    out = (end - start) / start.where(start > 0)
    return _clean_inf(out)


def _mv_end_log_zscore_within_tier(df):
    end = _num(df, 'mv_end_eur')
    lv = np.log10(end.where(end > 0))
    grp = lv.groupby(df['tier'])
    grp_mean = grp.transform('mean')
    grp_std = grp.transform('std')
    out = (lv - grp_mean) / grp_std.where(grp_std > 0)
    return _clean_inf(out)


def _competitive_level_index(df):
    tier = _num(df, 'tier')
    club_tier = _num(df, 'club_tier')
    return (tier - 1) * 4 + club_tier


def _minutes_per_appearance(df):
    minutes = _num(df, 'minutes')
    matches = _num(df, 'matches')
    out = minutes / matches.where(matches > 0)
    return _clean_inf(out)


def _injury_days_per_1000_minutes(df):
    inj = _num(df, 'inj_days_out')
    minutes = _num(df, 'minutes')
    out = inj * 1000 / minutes.where(minutes > 0)
    return _clean_inf(out)


def _clean_defending_ratio(df):
    won = _num(df, 'Defensive duels won, %')
    fouls = _num(df, 'Fouls per 90')
    out = won / fouls.where(fouls > 0)
    return _clean_inf(out)


def _aerial_duels_won_per_90(df):
    per90 = _num(df, 'Aerial duels per 90')
    won_pct = _num(df, 'Aerial duels won, %')
    return per90 * won_pct / 100


def _defensive_duels_won_per_90(df):
    per90 = _num(df, 'Defensive duels per 90')
    won_pct = _num(df, 'Defensive duels won, %')
    return per90 * won_pct / 100


def _successful_progressive_passes_per_90(df):
    per90 = _num(df, 'Progressive passes per 90')
    acc_pct = _num(df, 'Accurate progressive passes, %')
    return per90 * acc_pct / 100


def derive_features(df):
    feature_specs = [
        ('mv_growth_ratio_season',
         ['mv_start_eur', 'mv_end_eur'],
         _mv_growth_ratio_season),
        ('mv_end_log_zscore_within_tier',
         ['mv_end_eur', 'tier'],
         _mv_end_log_zscore_within_tier),
        ('competitive_level_index',
         ['club_tier', 'tier'],
         _competitive_level_index),
        ('minutes_per_appearance',
         ['minutes', 'matches'],
         _minutes_per_appearance),
        ('injury_days_per_1000_minutes',
         ['inj_days_out', 'minutes'],
         _injury_days_per_1000_minutes),
        ('clean_defending_ratio',
         ['Defensive duels won, %', 'Fouls per 90'],
         _clean_defending_ratio),
        ('aerial_duels_won_per_90',
         ['Aerial duels per 90', 'Aerial duels won, %'],
         _aerial_duels_won_per_90),
        ('defensive_duels_won_per_90',
         ['Defensive duels per 90', 'Defensive duels won, %'],
         _defensive_duels_won_per_90),
        ('successful_progressive_passes_per_90',
         ['Progressive passes per 90', 'Accurate progressive passes, %'],
         _successful_progressive_passes_per_90),
    ]

    result = {}
    for name, base_cols, func in feature_specs:
        if _has_columns(df, base_cols):
            result[name] = func(df).astype('float64')
        else:
            result[name] = _nan_series(df)

    return pd.DataFrame(result, index=df.index)