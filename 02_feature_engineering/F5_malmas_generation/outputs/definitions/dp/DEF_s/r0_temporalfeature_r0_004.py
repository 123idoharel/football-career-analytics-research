def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype='float64')


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    # tier_step_up_on_move
    req = ['tier', 'tier_d']
    if _missing_columns(df, req):
        out['tier_step_up_on_move'] = _nan_series(index)
    else:
        tier = _numeric_column(df, 'tier')
        tier_d = _numeric_column(df, 'tier_d')
        out['tier_step_up_on_move'] = (tier - tier_d).astype('float64')

    # defensive_actions_z_within_tier
    req = ['Successful defensive actions per 90', 'tier']
    if _missing_columns(df, req):
        out['defensive_actions_z_within_tier'] = _nan_series(index)
    else:
        vals = _numeric_column(df, 'Successful defensive actions per 90')
        tier = _numeric_column(df, 'tier')
        g = vals.groupby(tier)
        s = g.transform('std')
        m = g.transform('mean')
        z = (vals - m).where(s > 0) / s.where(s > 0)
        out['defensive_actions_z_within_tier'] = z.astype('float64')

    # club_tier_move_within_division
    req = ['club_tier', 'club_tier_d']
    if _missing_columns(df, req):
        out['club_tier_move_within_division'] = _nan_series(index)
    else:
        out['club_tier_move_within_division'] = (
            _numeric_column(df, 'club_tier') - _numeric_column(df, 'club_tier_d')
        ).astype('float64')

    # direct_play_share
    req = ['Long passes per 90', 'Passes per 90']
    if _missing_columns(df, req):
        out['direct_play_share'] = _nan_series(index)
    else:
        long_p = _numeric_column(df, 'Long passes per 90')
        passes = _numeric_column(df, 'Passes per 90')
        out['direct_play_share'] = (long_p / passes.where(passes > 0)).astype('float64')

    # successful_progressive_passes_per_90
    req = ['Progressive passes per 90', 'Accurate progressive passes, %']
    if _missing_columns(df, req):
        out['successful_progressive_passes_per_90'] = _nan_series(index)
    else:
        prog = _numeric_column(df, 'Progressive passes per 90')
        acc = _numeric_column(df, 'Accurate progressive passes, %')
        out['successful_progressive_passes_per_90'] = (prog * acc / 100).astype('float64')

    # defensive_duels_won_per_90
    req = ['Defensive duels per 90', 'Defensive duels won, %']
    if _missing_columns(df, req):
        out['defensive_duels_won_per_90'] = _nan_series(index)
    else:
        duels = _numeric_column(df, 'Defensive duels per 90')
        won = _numeric_column(df, 'Defensive duels won, %')
        out['defensive_duels_won_per_90'] = (duels * won / 100).astype('float64')

    # fouls_per_defensive_duel
    req = ['Fouls per 90', 'Defensive duels per 90']
    if _missing_columns(df, req):
        out['fouls_per_defensive_duel'] = _nan_series(index)
    else:
        fouls = _numeric_column(df, 'Fouls per 90')
        duels = _numeric_column(df, 'Defensive duels per 90')
        out['fouls_per_defensive_duel'] = (fouls / duels.where(duels > 0)).astype('float64')

    # minutes_per_appearance
    req = ['minutes', 'matches']
    if _missing_columns(df, req):
        out['minutes_per_appearance'] = _nan_series(index)
    else:
        mins = _numeric_column(df, 'minutes')
        matches = _numeric_column(df, 'matches')
        out['minutes_per_appearance'] = (mins / matches.where(matches > 0)).astype('float64')

    # aerial_duels_won_per_90
    req = ['Aerial duels per 90', 'Aerial duels won, %']
    if _missing_columns(df, req):
        out['aerial_duels_won_per_90'] = _nan_series(index)
    else:
        aerial = _numeric_column(df, 'Aerial duels per 90')
        won = _numeric_column(df, 'Aerial duels won, %')
        out['aerial_duels_won_per_90'] = (aerial * won / 100).astype('float64')

    # injury_days_per_1000_minutes
    req = ['inj_days_out', 'minutes']
    if _missing_columns(df, req):
        out['injury_days_per_1000_minutes'] = _nan_series(index)
    else:
        inj = _numeric_column(df, 'inj_days_out')
        mins = _numeric_column(df, 'minutes')
        out['injury_days_per_1000_minutes'] = (1000 * inj / mins.where(mins > 0)).astype('float64')

    return out