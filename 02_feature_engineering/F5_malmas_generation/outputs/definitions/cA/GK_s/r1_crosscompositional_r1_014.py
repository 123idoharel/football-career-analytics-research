def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _average_shot_quality_faced(df):
    cols = ['xG against per 90', 'Shots against per 90']
    if not _has_columns(df, cols):
        return _nan_series(df)
    xg = _numeric_col(df, 'xG against per 90')
    shots = _numeric_col(df, 'Shots against per 90')
    denom = shots.where(shots > 0)
    return xg / denom


def _saves_per_expected_goal_faced(df):
    cols = ['Save rate, %', 'Shots against per 90', 'xG against per 90']
    if not _has_columns(df, cols):
        return _nan_series(df)
    save_rate = _numeric_col(df, 'Save rate, %')
    shots = _numeric_col(df, 'Shots against per 90')
    xg = _numeric_col(df, 'xG against per 90')
    denom = xg.where(xg > 0)
    return ((save_rate / 100) * shots) / denom


def _sweeping_share_of_defensive_actions(df):
    cols = ['Exits per 90', 'Successful defensive actions per 90']
    if not _has_columns(df, cols):
        return _nan_series(df)
    exits = _numeric_col(df, 'Exits per 90')
    defensive = _numeric_col(df, 'Successful defensive actions per 90')
    total = exits + defensive
    denom = total.where(total > 0)
    return exits / denom


def _height_adjusted_aerial_wins_per_90(df):
    cols = ['Aerial duels per 90', 'Aerial duels won, %', 'height']
    if not _has_columns(df, cols):
        return _nan_series(df)
    duels = _numeric_col(df, 'Aerial duels per 90')
    won_pct = _numeric_col(df, 'Aerial duels won, %')
    height = _numeric_col(df, 'height')
    height_m = height / 100
    denom = height_m.where(height > 0)
    return (duels * won_pct / 100) / denom


def _competitive_ladder_position_per_year_of_age(df):
    cols = ['competitive_level_rank', 'age']
    if not _has_columns(df, cols):
        return _nan_series(df)
    age = _numeric_col(df, 'age')
    # Use the tier/club_tier composite when those columns exist,
    # otherwise fall back to the declared base column competitive_level_rank.
    if _has_columns(df, ['tier', 'club_tier']):
        tier = _numeric_col(df, 'tier')
        club_tier = _numeric_col(df, 'club_tier')
        standing = (tier - 1) * 4 + club_tier
    else:
        standing = _numeric_col(df, 'competitive_level_rank')
    denom = age.where(age > 0)
    return standing / denom


def _goals_conceded_per_non_clean_sheet_share(df):
    cols = ['Conceded goals per 90', 'clean_sheet_rate']
    if not _has_columns(df, cols):
        return _nan_series(df)
    conceded = _numeric_col(df, 'Conceded goals per 90')
    cs_rate = _numeric_col(df, 'clean_sheet_rate')
    non_cs = 1 - cs_rate
    denom = non_cs.where(non_cs > 0)
    return conceded / denom


def _minutes_share_of_available_match_time(df):
    cols = ['minutes', 'matches']
    if not _has_columns(df, cols):
        return _nan_series(df)
    minutes = _numeric_col(df, 'minutes')
    matches = _numeric_col(df, 'matches')
    denom = (matches * 90).where(matches > 0)
    return minutes / denom


def _injury_days_per_appearance(df):
    cols = ['inj_days_out', 'matches']
    if not _has_columns(df, cols):
        return _nan_series(df)
    inj = _numeric_col(df, 'inj_days_out')
    matches = _numeric_col(df, 'matches')
    denom = matches.where(matches > 0)
    return inj / denom


def _prevention_consistency_index(df):
    cols = ['Prevented goals per 90', 'Save rate, %', 'clean_sheet_rate']
    if not _has_columns(df, cols):
        return _nan_series(df)
    prevented = _numeric_col(df, 'Prevented goals per 90')
    save_rate = _numeric_col(df, 'Save rate, %')
    cs_rate = _numeric_col(df, 'clean_sheet_rate')
    return prevented * cs_rate * (save_rate / 100)


def derive_goalkeeper_features(df):
    features = {
        'average_shot_quality_faced': _average_shot_quality_faced(df),
        'saves_per_expected_goal_faced': _saves_per_expected_goal_faced(df),
        'sweeping_share_of_defensive_actions': _sweeping_share_of_defensive_actions(df),
        'height_adjusted_aerial_wins_per_90': _height_adjusted_aerial_wins_per_90(df),
        'competitive_ladder_position_per_year_of_age': _competitive_ladder_position_per_year_of_age(df),
        'goals_conceded_per_non_clean_sheet_share': _goals_conceded_per_non_clean_sheet_share(df),
        'minutes_share_of_available_match_time': _minutes_share_of_available_match_time(df),
        'injury_days_per_appearance': _injury_days_per_appearance(df),
        'prevention_consistency_index': _prevention_consistency_index(df),
    }
    return pd.DataFrame(features, index=df.index)