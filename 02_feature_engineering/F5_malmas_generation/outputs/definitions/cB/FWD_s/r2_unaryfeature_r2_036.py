def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _label_by_conditions(index, conditions, labels):
    out = pd.Series(np.nan, index=index, dtype=object)
    for cond, lab in zip(conditions, labels):
        cond = cond.fillna(False).astype(bool)
        out = out.mask(cond & out.isna(), lab)
    return out


def derive_features(df):
    idx = df.index

    age = _safe_numeric(df, 'age')
    if age is None:
        age_phase = pd.Series(np.nan, index=idx, dtype=object)
    else:
        age_phase = _label_by_conditions(
            idx,
            [age < 23, (age >= 23) & (age <= 28), age > 28],
            ['pre_peak', 'peak', 'post_peak'],
        )

    mv_end = _safe_numeric(df, 'mv_end_eur')
    if mv_end is None:
        mv_band = pd.Series(np.nan, index=idx, dtype=object)
    else:
        valid = mv_end > 0
        mv_band = _label_by_conditions(
            idx,
            [
                valid & (mv_end < 1_000_000),
                valid & (mv_end >= 1_000_000) & (mv_end < 5_000_000),
                valid & (mv_end >= 5_000_000) & (mv_end < 20_000_000),
                valid & (mv_end >= 20_000_000),
            ],
            ['under_1m', '1m_to_5m', '5m_to_20m', 'over_20m'],
        )

    mv_start = _safe_numeric(df, 'mv_start_eur')
    if mv_start is None:
        log_mv_start = pd.Series(np.nan, index=idx, dtype=float)
    else:
        log_mv_start = np.log(mv_start.where(mv_start > 0)).astype(float)

    shots_acc = _safe_numeric(df, 'Shots on target, %')
    if shots_acc is None:
        acc_band = pd.Series(np.nan, index=idx, dtype=object)
    else:
        acc_band = _label_by_conditions(
            idx,
            [shots_acc < 30, (shots_acc >= 30) & (shots_acc < 50), shots_acc >= 50],
            ['low', 'mid', 'high'],
        )

    aerial = _safe_numeric(df, 'Aerial duels per 90')
    if aerial is None:
        aerial_band = pd.Series(np.nan, index=idx, dtype=object)
    else:
        aerial_band = _label_by_conditions(
            idx,
            [aerial < 2.5, (aerial >= 2.5) & (aerial < 7.5), aerial >= 7.5],
            ['low_aerial', 'medium_aerial', 'target_man'],
        )

    touches = _safe_numeric(df, 'Touches in box per 90')
    if touches is None:
        log_touches = pd.Series(np.nan, index=idx, dtype=float)
    else:
        log_touches = np.log1p(touches.where(touches >= 0)).astype(float)

    return pd.DataFrame(
        {
            'age_career_phase': age_phase,
            'mv_end_value_band': mv_band,
            'log_mv_start_eur': log_mv_start,
            'shot_accuracy_band': acc_band,
            'aerial_role_band': aerial_band,
            'log1p_touches_in_box_per90': log_touches,
        },
        index=idx,
    )