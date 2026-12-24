def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _positive(s):
    return s.where(s > 0)


def _safe_divide(num, den):
    return num / _positive(den)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def engineer_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # log_mv_end_per_minute
    cols = ['mv_end_eur', 'minutes']
    if all(c in df.columns for c in cols):
        mv = _get_numeric(df, 'mv_end_eur')
        mins = _get_numeric(df, 'minutes')
        out['log_mv_end_per_minute'] = np.log(_positive(mv)) - np.log(_positive(mins))
    else:
        out['log_mv_end_per_minute'] = _nan_series(idx)

    # injury_days_per_1000_minutes
    cols = ['inj_days_out', 'minutes']
    if all(c in df.columns for c in cols):
        inj = _get_numeric(df, 'inj_days_out')
        mins = _get_numeric(df, 'minutes')
        out['injury_days_per_1000_minutes'] = inj / (_positive(mins) / 1000)
    else:
        out['injury_days_per_1000_minutes'] = _nan_series(idx)

    # goals_per_shot_on_target
    cols = ['Goals per 90', 'Shots per 90', 'Shots on target, %']
    if all(c in df.columns for c in cols):
        goals = _get_numeric(df, 'Goals per 90')
        shots = _get_numeric(df, 'Shots per 90')
        pct = _get_numeric(df, 'Shots on target, %')
        sot = shots * pct / 100
        out['goals_per_shot_on_target'] = _safe_divide(goals, sot)
    else:
        out['goals_per_shot_on_target'] = _nan_series(idx)

    # left_flank_cross_share
    cols = ['Crosses from left flank per 90', 'Crosses from right flank per 90']
    if all(c in df.columns for c in cols):
        left = _get_numeric(df, 'Crosses from left flank per 90')
        right = _get_numeric(df, 'Crosses from right flank per 90')
        out['left_flank_cross_share'] = _safe_divide(left, left + right)
    else:
        out['left_flank_cross_share'] = _nan_series(idx)

    # progressive_carry_to_pass_ratio
    cols = ['Progressive runs per 90', 'Progressive passes per 90']
    if all(c in df.columns for c in cols):
        runs = _get_numeric(df, 'Progressive runs per 90')
        prog_pass = _get_numeric(df, 'Progressive passes per 90')
        out['progressive_carry_to_pass_ratio'] = _safe_divide(runs, prog_pass)
    else:
        out['progressive_carry_to_pass_ratio'] = _nan_series(idx)

    # long_pass_share_of_passing
    cols = ['Long passes per 90', 'Passes per 90']
    if all(c in df.columns for c in cols):
        long_p = _get_numeric(df, 'Long passes per 90')
        passes = _get_numeric(df, 'Passes per 90')
        out['long_pass_share_of_passing'] = _safe_divide(long_p, passes)
    else:
        out['long_pass_share_of_passing'] = _nan_series(idx)

    # aerial_share_of_total_duels
    cols = ['Aerial duels per 90', 'Duels per 90']
    if all(c in df.columns for c in cols):
        aerial = _get_numeric(df, 'Aerial duels per 90')
        duels = _get_numeric(df, 'Duels per 90')
        out['aerial_share_of_total_duels'] = _safe_divide(aerial, duels)
    else:
        out['aerial_share_of_total_duels'] = _nan_series(idx)

    # fouls_drawn_share
    cols = ['Fouls suffered per 90', 'Fouls per 90']
    if all(c in df.columns for c in cols):
        suffered = _get_numeric(df, 'Fouls suffered per 90')
        committed = _get_numeric(df, 'Fouls per 90')
        out['fouls_drawn_share'] = _safe_divide(suffered, suffered + committed)
    else:
        out['fouls_drawn_share'] = _nan_series(idx)

    # successful_box_passes_per90
    cols = ['Passes to penalty area per 90', 'Accurate passes to penalty area, %']
    if all(c in df.columns for c in cols):
        box = _get_numeric(df, 'Passes to penalty area per 90')
        acc = _get_numeric(df, 'Accurate passes to penalty area, %')
        out['successful_box_passes_per90'] = box * acc / 100
    else:
        out['successful_box_passes_per90'] = _nan_series(idx)

    return out