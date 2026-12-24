def _numeric_or_none(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _band(values, conditions, labels):
    result = np.select(conditions, labels, default=None)
    return pd.Series(result, index=values.index, dtype=object)


def derive_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    age = _numeric_or_none(df, 'age')
    if age is None:
        out['age_career_phase'] = pd.Series(np.nan, index=idx, dtype=object)
    else:
        known = age.notna()
        out['age_career_phase'] = _band(
            age,
            [known & (age < 23), known & (age >= 23) & (age <= 28), known & (age > 28)],
            ['pre_peak', 'peak', 'post_peak'],
        )

    mv_end = _numeric_or_none(df, 'mv_end_eur')
    if mv_end is None:
        out['mv_end_value_band'] = pd.Series(np.nan, index=idx, dtype=object)
    else:
        valid = mv_end > 0
        out['mv_end_value_band'] = _band(
            mv_end,
            [
                valid & (mv_end < 1_000_000),
                valid & (mv_end >= 1_000_000) & (mv_end < 5_000_000),
                valid & (mv_end >= 5_000_000) & (mv_end < 20_000_000),
                valid & (mv_end >= 20_000_000),
            ],
            ['under_1m', '1m_to_5m', '5m_to_20m', 'over_20m'],
        )

    mv_start = _numeric_or_none(df, 'mv_start_eur')
    if mv_start is None:
        out['log_mv_start_eur'] = pd.Series(np.nan, index=idx, dtype=float)
    else:
        out['log_mv_start_eur'] = np.log(mv_start.where(mv_start > 0)).astype(float)

    shots_acc = _numeric_or_none(df, 'Shots on target, %')
    if shots_acc is None:
        out['shot_accuracy_band'] = pd.Series(np.nan, index=idx, dtype=object)
    else:
        known = shots_acc.notna()
        out['shot_accuracy_band'] = _band(
            shots_acc,
            [
                known & (shots_acc < 30),
                known & (shots_acc >= 30) & (shots_acc < 50),
                known & (shots_acc >= 50),
            ],
            ['low', 'mid', 'high'],
        )

    aerial = _numeric_or_none(df, 'Aerial duels per 90')
    if aerial is None:
        out['aerial_role_band'] = pd.Series(np.nan, index=idx, dtype=object)
    else:
        known = aerial.notna()
        out['aerial_role_band'] = _band(
            aerial,
            [
                known & (aerial < 2.5),
                known & (aerial >= 2.5) & (aerial < 7.5),
                known & (aerial >= 7.5),
            ],
            ['low_aerial', 'medium_aerial', 'target_man'],
        )

    touches = _numeric_or_none(df, 'Touches in box per 90')
    if touches is None:
        out['log1p_touches_in_box_per90'] = pd.Series(np.nan, index=idx, dtype=float)
    else:
        out['log1p_touches_in_box_per90'] = np.log1p(touches.where(touches >= 0)).astype(float)

    return out[[
        'age_career_phase',
        'mv_end_value_band',
        'log_mv_start_eur',
        'shot_accuracy_band',
        'aerial_role_band',
        'log1p_touches_in_box_per90',
    ]]