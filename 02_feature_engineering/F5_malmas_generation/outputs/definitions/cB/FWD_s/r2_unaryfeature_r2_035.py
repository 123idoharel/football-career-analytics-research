def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _missing_object_series(index):
    return pd.Series(np.nan, index=index, dtype=object)


def _missing_float_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _assign_labels(index, conditions, labels):
    out = _missing_object_series(index)
    for cond, lab in zip(conditions, labels):
        cond = cond.fillna(False).astype(bool)
        out = out.mask(cond & out.isna(), lab)
    return out


def _age_career_phase(df):
    if 'age' not in df.columns:
        return _missing_object_series(df.index)
    age = _numeric_series(df, 'age')
    return _assign_labels(
        df.index,
        [age < 23, (age >= 23) & (age <= 28), age > 28],
        ['pre_peak', 'peak', 'post_peak'],
    )


def _mv_end_value_band(df):
    if 'mv_end_eur' not in df.columns:
        return _missing_object_series(df.index)
    mv = _numeric_series(df, 'mv_end_eur')
    valid = mv > 0
    return _assign_labels(
        df.index,
        [
            valid & (mv < 1_000_000),
            valid & (mv >= 1_000_000) & (mv < 5_000_000),
            valid & (mv >= 5_000_000) & (mv < 20_000_000),
            valid & (mv >= 20_000_000),
        ],
        ['under_1m', '1m_to_5m', '5m_to_20m', 'over_20m'],
    )


def _log_mv_start_eur(df):
    if 'mv_start_eur' not in df.columns:
        return _missing_float_series(df.index)
    mv = _numeric_series(df, 'mv_start_eur')
    return np.log(mv.where(mv > 0)).astype(float)


def _shot_accuracy_band(df):
    col = 'Shots on target, %'
    if col not in df.columns:
        return _missing_object_series(df.index)
    v = _numeric_series(df, col)
    return _assign_labels(
        df.index,
        [v < 30, (v >= 30) & (v < 50), v >= 50],
        ['low', 'mid', 'high'],
    )


def _aerial_role_band(df):
    col = 'Aerial duels per 90'
    if col not in df.columns:
        return _missing_object_series(df.index)
    v = _numeric_series(df, col)
    return _assign_labels(
        df.index,
        [v < 2.5, (v >= 2.5) & (v < 7.5), v >= 7.5],
        ['low_aerial', 'medium_aerial', 'target_man'],
    )


def _log1p_touches_in_box_per90(df):
    col = 'Touches in box per 90'
    if col not in df.columns:
        return _missing_float_series(df.index)
    v = _numeric_series(df, col)
    return np.log1p(v.where(v >= 0)).astype(float)


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result['age_career_phase'] = _age_career_phase(df)
    result['mv_end_value_band'] = _mv_end_value_band(df)
    result['log_mv_start_eur'] = _log_mv_start_eur(df)
    result['shot_accuracy_band'] = _shot_accuracy_band(df)
    result['aerial_role_band'] = _aerial_role_band(df)
    result['log1p_touches_in_box_per90'] = _log1p_touches_in_box_per90(df)
    return result