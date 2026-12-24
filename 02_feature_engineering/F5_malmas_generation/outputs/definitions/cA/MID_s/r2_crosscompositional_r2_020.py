def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _safe_ratio(numerator, denominator):
    # Denominators that are missing or <= 0 become NaN, so the division yields NaN.
    safe_den = denominator.where(denominator > 0)
    return numerator / safe_den


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def generate_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # tackle_style_share
    sliding = _get_numeric(df, 'Sliding tackles per 90')
    duels = _get_numeric(df, 'Defensive duels per 90')
    if sliding is not None and duels is not None:
        out['tackle_style_share'] = _safe_ratio(sliding, duels)
    else:
        out['tackle_style_share'] = _nan_series(idx)

    # interception_share_of_defensive_actions
    interceptions = _get_numeric(df, 'Interceptions per 90')
    successful = _get_numeric(df, 'Successful defensive actions per 90')
    if interceptions is not None and successful is not None:
        out['interception_share_of_defensive_actions'] = _safe_ratio(interceptions, successful)
    else:
        out['interception_share_of_defensive_actions'] = _nan_series(idx)

    # long_pass_distance_volume
    long_passes = _get_numeric(df, 'Long passes per 90')
    long_len = _get_numeric(df, 'Average long pass length, m')
    if long_passes is not None and long_len is not None:
        out['long_pass_distance_volume'] = long_passes * long_len
    else:
        out['long_pass_distance_volume'] = _nan_series(idx)

    # injury_single_spell_share
    inj_max = _get_numeric(df, 'inj_max_days')
    inj_out = _get_numeric(df, 'inj_days_out')
    if inj_max is not None and inj_out is not None:
        out['injury_single_spell_share'] = _safe_ratio(inj_max, inj_out)
    else:
        out['injury_single_spell_share'] = _nan_series(idx)

    # flank_crossing_asymmetry
    left = _get_numeric(df, 'Accurate crosses from left flank, %')
    right = _get_numeric(df, 'Accurate crosses from right flank, %')
    if left is not None and right is not None:
        out['flank_crossing_asymmetry'] = left - right
    else:
        out['flank_crossing_asymmetry'] = _nan_series(idx)

    # box_touch_to_shot_ratio
    box_touches = _get_numeric(df, 'Touches in box per 90')
    shots = _get_numeric(df, 'Shots per 90')
    if box_touches is not None and shots is not None:
        out['box_touch_to_shot_ratio'] = _safe_ratio(box_touches, shots)
    else:
        out['box_touch_to_shot_ratio'] = _nan_series(idx)

    # card_per_foul_ratio
    yellow = _get_numeric(df, 'Yellow cards per 90')
    fouls = _get_numeric(df, 'Fouls per 90')
    if yellow is not None and fouls is not None:
        out['card_per_foul_ratio'] = _safe_ratio(yellow, fouls)
    else:
        out['card_per_foul_ratio'] = _nan_series(idx)

    # goal_minus_xg_per90
    goals = _get_numeric(df, 'Goals per 90')
    xg = _get_numeric(df, 'xG per 90')
    if goals is not None and xg is not None:
        out['goal_minus_xg_per90'] = goals - xg
    else:
        out['goal_minus_xg_per90'] = _nan_series(idx)

    # received_long_pass_share
    rec_long = _get_numeric(df, 'Received long passes per 90')
    rec_all = _get_numeric(df, 'Received passes per 90')
    if rec_long is not None and rec_all is not None:
        out['received_long_pass_share'] = _safe_ratio(rec_long, rec_all)
    else:
        out['received_long_pass_share'] = _nan_series(idx)

    # xA_per90_vs_tier_mean
    xa = _get_numeric(df, 'xA per 90')
    if xa is not None and 'tier' in df.columns:
        tier_mean = xa.groupby(df['tier']).transform('mean')
        out['xA_per90_vs_tier_mean'] = xa - tier_mean
    else:
        out['xA_per90_vs_tier_mean'] = _nan_series(idx)

    return out