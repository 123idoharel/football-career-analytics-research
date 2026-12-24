def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype('float64')


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _safe_ratio(num, den):
    # Denominator values that are not strictly positive (including NaN) become NaN,
    # so the division never hits zero and no imputation occurs.
    den_ok = den.where(den > 0)
    return num / den_ok


def _box_pass_precision_edge(df):
    base = 'Accurate passes to penalty area, %'
    ref = 'Accurate passes, %'
    if base not in df.columns or ref not in df.columns:
        return _nan_series(df)
    a = _get_numeric(df, base)
    b = _get_numeric(df, ref)
    return a - b


def _target_play_share_of_receptions(df):
    num_col = 'Received long passes per 90'
    den_col = 'Received passes per 90'
    if num_col not in df.columns or den_col not in df.columns:
        return _nan_series(df)
    return _safe_ratio(_get_numeric(df, num_col), _get_numeric(df, den_col))


def _defensive_engagement_efficiency(df):
    num_col = 'Successful defensive actions per 90'
    den_col = 'Defensive duels per 90'
    if num_col not in df.columns or den_col not in df.columns:
        return _nan_series(df)
    return _safe_ratio(_get_numeric(df, num_col), _get_numeric(df, den_col))


def _injury_concentration_share(df):
    num_col = 'inj_max_days'
    den_col = 'inj_days_out'
    if num_col not in df.columns or den_col not in df.columns:
        return _nan_series(df)
    return _safe_ratio(_get_numeric(df, num_col), _get_numeric(df, den_col))


def _cutback_share_of_crosses(df):
    num_col = 'Crosses to goalie box per 90'
    den_col = 'Crosses per 90'
    if num_col not in df.columns or den_col not in df.columns:
        return _nan_series(df)
    return _safe_ratio(_get_numeric(df, num_col), _get_numeric(df, den_col))


def _successful_through_passes_per90(df):
    volume_col = 'Through passes per 90'
    acc_col = 'Accurate through passes, %'
    if volume_col not in df.columns or acc_col not in df.columns:
        return _nan_series(df)
    volume = _get_numeric(df, volume_col)
    accuracy = _get_numeric(df, acc_col)
    return volume * accuracy / 100.0


def _acceleration_per_dribble(df):
    num_col = 'Accelerations per 90'
    den_col = 'Dribbles per 90'
    if num_col not in df.columns or den_col not in df.columns:
        return _nan_series(df)
    return _safe_ratio(_get_numeric(df, num_col), _get_numeric(df, den_col))


def _flank_crossing_accuracy_gap(df):
    left_col = 'Accurate crosses from left flank, %'
    right_col = 'Accurate crosses from right flank, %'
    if left_col not in df.columns or right_col not in df.columns:
        return _nan_series(df)
    return _get_numeric(df, left_col) - _get_numeric(df, right_col)


def _long_pass_length_vs_tier_median(df):
    val_col = 'Average long pass length, m'
    if val_col not in df.columns or 'tier' not in df.columns:
        return _nan_series(df)
    values = _get_numeric(df, val_col)
    # Group only by tier; rows with missing tier or missing value yield NaN.
    tier_median = values.groupby(df['tier']).transform('median')
    return values - tier_median


def build_derived_features(df):
    features = {
        'box_pass_precision_edge': _box_pass_precision_edge(df),
        'target_play_share_of_receptions': _target_play_share_of_receptions(df),
        'defensive_engagement_efficiency': _defensive_engagement_efficiency(df),
        'injury_concentration_share': _injury_concentration_share(df),
        'cutback_share_of_crosses': _cutback_share_of_crosses(df),
        'successful_through_passes_per90': _successful_through_passes_per90(df),
        'acceleration_per_dribble': _acceleration_per_dribble(df),
        'flank_crossing_accuracy_gap': _flank_crossing_accuracy_gap(df),
        'long_pass_length_vs_tier_median': _long_pass_length_vs_tier_median(df),
    }
    return pd.DataFrame(features, index=df.index)