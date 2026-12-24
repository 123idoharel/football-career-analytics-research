def _to_numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _positive_ratio(num, den):
    # Denominators that are zero, negative or missing yield NaN, avoiding division warnings.
    den_clean = den.where(den > 0)
    return num / den_clean


def _conceded_vs_club_tier(df):
    conceded = _to_numeric_series(df, 'Conceded goals per 90')
    tier = df['club_tier']
    group_mean = conceded.groupby(tier).transform('mean')
    return conceded - group_mean


def _prevented_share_of_xg(df):
    prevented = _to_numeric_series(df, 'Prevented goals per 90')
    xg_against = _to_numeric_series(df, 'xG against per 90')
    return _positive_ratio(prevented, xg_against)


def _completed_long_passes(df):
    long_passes = _to_numeric_series(df, 'Long passes per 90')
    accuracy = _to_numeric_series(df, 'Accurate long passes, %')
    return long_passes * accuracy / 100


def _log_mv_vs_tier_mean(df):
    mv = _to_numeric_series(df, 'mv_season_start_eur')
    log_mv = np.log(mv.where(mv > 0))
    tier_mean = log_mv.groupby(df['tier']).transform('mean')
    return log_mv - tier_mean


def _exits_per_shot(df):
    exits = _to_numeric_series(df, 'Exits per 90')
    shots = _to_numeric_series(df, 'Shots against per 90')
    return _positive_ratio(exits, shots)


def _single_spell_injury_share(df):
    max_days = _to_numeric_series(df, 'inj_max_days')
    days_out = _to_numeric_series(df, 'inj_days_out')
    return _positive_ratio(max_days, days_out)


def _forward_pass_share(df):
    forward = _to_numeric_series(df, 'Forward passes per 90')
    passes = _to_numeric_series(df, 'Passes per 90')
    return _positive_ratio(forward, passes)


def engineer_keeper_features(df):
    feature_specs = [
        ('conceded_goals_vs_club_tier',
         ['Conceded goals per 90', 'club_tier'],
         _conceded_vs_club_tier),
        ('prevented_goals_share_of_expected_conceded',
         ['Prevented goals per 90', 'xG against per 90'],
         _prevented_share_of_xg),
        ('completed_long_passes_per_90',
         ['Long passes per 90', 'Accurate long passes, %'],
         _completed_long_passes),
        ('log_market_value_vs_tier_mean',
         ['mv_season_start_eur', 'tier'],
         _log_mv_vs_tier_mean),
        ('exits_per_shot_faced',
         ['Exits per 90', 'Shots against per 90'],
         _exits_per_shot),
        ('single_spell_share_of_injury_days',
         ['inj_max_days', 'inj_days_out'],
         _single_spell_injury_share),
        ('forward_pass_share',
         ['Forward passes per 90', 'Passes per 90'],
         _forward_pass_share),
    ]

    out = pd.DataFrame(index=df.index)

    for name, required_cols, compute in feature_specs:
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            out[name] = pd.Series(np.nan, index=df.index, dtype='float64')
            continue
        values = compute(df)
        out[name] = pd.to_numeric(values, errors='coerce').astype('float64')

    return out[[name for name, _, _ in feature_specs]]