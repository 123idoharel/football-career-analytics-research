def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _cell_median_residual(values, df):
    if 'tier' in df.columns and 'club_tier' in df.columns:
        keys = [df['tier'], df['club_tier']]
        cell_med = values.groupby(keys).transform('median')
    else:
        cell_med = pd.Series(values.median(), index=df.index, dtype='float64')
    return values - cell_med


def _cell_median_residual_for_column(df, name):
    if name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype='float64')
    values = pd.to_numeric(df[name], errors='coerce')
    if 'tier' in df.columns and 'club_tier' in df.columns:
        cell_med = values.groupby([df['tier'], df['club_tier']]).transform('median')
    else:
        cell_med = pd.Series(values.median(), index=df.index, dtype='float64')
    return values - cell_med


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # pre_assist_creation_depth_share
    a1 = _numeric_col(df, 'Assists per 90')
    a2 = _numeric_col(df, 'Second assists per 90')
    a3 = _numeric_col(df, 'Third assists per 90')
    den = a1 + a2 + a3
    num = a2 + a3
    out['pre_assist_creation_depth_share'] = num / den.where(den > 0)

    # successful_dribbles_per_90_vs_tier_club_median
    dpk = _numeric_col(df, 'Dribbles per 90')
    dsp = _numeric_col(df, 'Successful dribbles, %')
    sdp = dpk * dsp / 100
    out['successful_dribbles_per_90_vs_tier_club_median'] = _cell_median_residual(sdp, df)

    # wide_vs_central_creation_share
    crosses = _numeric_col(df, 'Crosses per 90')
    key_p = _numeric_col(df, 'Key passes per 90')
    den = crosses + key_p
    out['wide_vs_central_creation_share'] = crosses / den.where(den > 0)

    # deep_completion_per_final_third_entry
    deep = _numeric_col(df, 'Deep completions per 90')
    ft = _numeric_col(df, 'Passes to final third per 90')
    out['deep_completion_per_final_third_entry'] = deep / ft.where(ft > 0)

    # ball_winning_vs_peer_cell_median
    intc = _numeric_col(df, 'Interceptions per 90')
    slid = _numeric_col(df, 'Sliding tackles per 90')
    bw = intc + slid
    out['ball_winning_vs_peer_cell_median'] = _cell_median_residual(bw, df)

    # duel_success_vs_peer_cell_median
    out['duel_success_vs_peer_cell_median'] = _cell_median_residual_for_column(df, 'Duels won, %')

    # aerial_duels_won_per_90
    aer = _numeric_col(df, 'Aerial duels per 90')
    aer_pct = _numeric_col(df, 'Aerial duels won, %')
    out['aerial_duels_won_per_90'] = aer * aer_pct / 100

    # finishing_over_expectation
    goals = _numeric_col(df, 'Goals per 90')
    xg = _numeric_col(df, 'xG per 90')
    out['finishing_over_expectation'] = goals - xg

    # box_touch_to_shot_conversion
    box = _numeric_col(df, 'Touches in box per 90')
    shots = _numeric_col(df, 'Shots per 90')
    out['box_touch_to_shot_conversion'] = shots / box.where(box > 0)

    return out