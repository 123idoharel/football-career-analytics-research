def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _safe_divide(numerator, denominator):
    # Divide only where the denominator is strictly positive; otherwise NaN.
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _inj_days_per_1000_minutes(df):
    days = _numeric_series(df, 'inj_days_out')
    minutes = _numeric_series(df, 'minutes')
    return _safe_divide(days, minutes) * 1000


def _successful_attacking_actions_per_box_touch(df):
    actions = _numeric_series(df, 'Successful attacking actions per 90')
    touches = _numeric_series(df, 'Touches in box per 90')
    return _safe_divide(actions, touches)


def _offensive_duels_won_per90(df):
    duels = _numeric_series(df, 'Offensive duels per 90')
    pct = _numeric_series(df, 'Offensive duels won, %')
    return duels * pct / 100


def _shots_on_target_per90(df):
    shots = _numeric_series(df, 'Shots per 90')
    pct = _numeric_series(df, 'Shots on target, %')
    return shots * pct / 100


def _successful_penalty_area_passes_per90(df):
    passes = _numeric_series(df, 'Passes to penalty area per 90')
    pct = _numeric_series(df, 'Accurate passes to penalty area, %')
    return passes * pct / 100


def _flank_crossing_asymmetry(df):
    left = _numeric_series(df, 'Crosses from left flank per 90')
    right = _numeric_series(df, 'Crosses from right flank per 90')
    total = left + right
    return _safe_divide((left - right).abs(), total)


def _direct_play_share(df):
    long_passes = _numeric_series(df, 'Long passes per 90')
    passes = _numeric_series(df, 'Passes per 90')
    return _safe_divide(long_passes, passes)


def _defensive_duels_won_per90(df):
    duels = _numeric_series(df, 'Defensive duels per 90')
    pct = _numeric_series(df, 'Defensive duels won, %')
    return duels * pct / 100


def _fouls_drawn_per_dribble(df):
    fouls = _numeric_series(df, 'Fouls suffered per 90')
    dribbles = _numeric_series(df, 'Dribbles per 90')
    return _safe_divide(fouls, dribbles)


def _progressive_carry_share(df):
    runs = _numeric_series(df, 'Progressive runs per 90')
    passes = _numeric_series(df, 'Progressive passes per 90')
    total = runs + passes
    return _safe_divide(runs, total)


_FEATURE_SPECS = [
    ('inj_days_per_1000_minutes', ['inj_days_out', 'minutes'], _inj_days_per_1000_minutes),
    ('successful_attacking_actions_per_box_touch',
     ['Successful attacking actions per 90', 'Touches in box per 90'],
     _successful_attacking_actions_per_box_touch),
    ('offensive_duels_won_per90',
     ['Offensive duels per 90', 'Offensive duels won, %'],
     _offensive_duels_won_per90),
    ('shots_on_target_per90',
     ['Shots per 90', 'Shots on target, %'],
     _shots_on_target_per90),
    ('successful_penalty_area_passes_per90',
     ['Passes to penalty area per 90', 'Accurate passes to penalty area, %'],
     _successful_penalty_area_passes_per90),
    ('flank_crossing_asymmetry',
     ['Crosses from left flank per 90', 'Crosses from right flank per 90'],
     _flank_crossing_asymmetry),
    ('direct_play_share',
     ['Long passes per 90', 'Passes per 90'],
     _direct_play_share),
    ('defensive_duels_won_per90',
     ['Defensive duels per 90', 'Defensive duels won, %'],
     _defensive_duels_won_per90),
    ('fouls_drawn_per_dribble',
     ['Fouls suffered per 90', 'Dribbles per 90'],
     _fouls_drawn_per_dribble),
    ('progressive_carry_share',
     ['Progressive runs per 90', 'Progressive passes per 90'],
     _progressive_carry_share),
]


def derive_features(df):
    out = {}
    for name, required_cols, func in _FEATURE_SPECS:
        if all(col in df.columns for col in required_cols):
            values = func(df)
            values = values.replace([np.inf, -np.inf], np.nan)
            out[name] = values.reindex(df.index)
    return pd.DataFrame(out, index=df.index)