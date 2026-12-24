def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _missing_feature(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype='float64')


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. completed_penalty_area_passes_per_90
    name = 'completed_penalty_area_passes_per_90'
    acc = _numeric_column(df, 'Accurate passes to penalty area, %')
    pen = _numeric_column(df, 'Passes to penalty area per 90')
    if acc is None or pen is None:
        out[name] = _missing_feature(df, name)
    else:
        out[name] = (acc / 100) * pen.where(pen > 0)

    # 2. progressive_pass_share
    name = 'progressive_pass_share'
    prog = _numeric_column(df, 'Progressive passes per 90')
    passes = _numeric_column(df, 'Passes per 90')
    if prog is None or passes is None:
        out[name] = _missing_feature(df, name)
    else:
        out[name] = prog / passes.where(passes > 0)

    # 3. successful_ball_carry_threat
    name = 'successful_ball_carry_threat'
    runs = _numeric_column(df, 'Progressive runs per 90')
    drib = _numeric_column(df, 'Successful dribbles, %')
    if runs is None or drib is None:
        out[name] = _missing_feature(df, name)
    else:
        out[name] = runs * drib / 100

    # 4. expected_goal_quality_per_box_touch
    name = 'expected_goal_quality_per_box_touch'
    xg = _numeric_column(df, 'xG per 90')
    box_touch = _numeric_column(df, 'Touches in box per 90')
    if xg is None or box_touch is None:
        out[name] = _missing_feature(df, name)
    else:
        out[name] = xg / box_touch.where(box_touch > 0)

    # 5. aerial_share_of_duels
    name = 'aerial_share_of_duels'
    aerial = _numeric_column(df, 'Aerial duels per 90')
    duels = _numeric_column(df, 'Duels per 90')
    if aerial is None or duels is None:
        out[name] = _missing_feature(df, name)
    else:
        out[name] = aerial / duels.where(duels > 0)

    # 6. average_minutes_per_appearance
    name = 'average_minutes_per_appearance'
    minutes = _numeric_column(df, 'minutes')
    matches = _numeric_column(df, 'matches')
    if minutes is None or matches is None:
        out[name] = _missing_feature(df, name)
    else:
        out[name] = minutes / matches.where(matches > 0)

    # 7. penalty_area_pass_percentile_within_tier
    name = 'penalty_area_pass_percentile_within_tier'
    pen_col = 'Passes to penalty area per 90'
    if pen_col not in df.columns or 'tier' not in df.columns or 'club_tier' not in df.columns:
        out[name] = _missing_feature(df, name)
    else:
        pen_vals = pd.to_numeric(df[pen_col], errors='coerce')
        tmp = pd.DataFrame({
            'tier': df['tier'],
            'club_tier': df['club_tier'],
            'val': pen_vals,
        }, index=df.index)
        ranked = tmp.groupby(['tier', 'club_tier'])['val'].rank(pct=True)
        out[name] = ranked.where(pen_vals.notna())

    # 8. duel_win_consistency_spread
    # Note: the transform references 'Offensive duels won, %' (not listed in base_columns);
    # it is used here as the third duel-type component.
    name = 'duel_win_consistency_spread'
    def_duel = _numeric_column(df, 'Defensive duels won, %')
    aer_duel = _numeric_column(df, 'Aerial duels won, %')
    off_duel = _numeric_column(df, 'Offensive duels won, %')
    if def_duel is None or aer_duel is None or off_duel is None:
        out[name] = _missing_feature(df, name)
    else:
        comp = pd.concat([def_duel, aer_duel, off_duel], axis=1)
        row_max = comp.max(axis=1, skipna=False)
        row_min = comp.min(axis=1, skipna=False)
        out[name] = row_max - row_min

    return out