_FEATURE_NAMES = [
    "injury_concentration_s1",
    "cross_flank_balance_s1",
    "fouls_suffered_cv_obs",
    "long_pass_length_trend_slope_obs",
    "defensive_workload_trend_slope_obs",
    "through_pass_accuracy_trend_slope_obs",
    "xg_per_shot_s1",
    "aerial_duel_win_trend_slope_obs",
    "penalty_goal_share_s1",
    "dribble_volume_trend_slope_obs",
]


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slope_rows(matrix, ks):
    """Row-wise least-squares slope of y on x = -k over non-null entries."""
    x = -np.asarray(ks, dtype=float)
    out = np.full(matrix.shape[0], np.nan)
    for i in range(matrix.shape[0]):
        row = matrix[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            out[i] = np.polyfit(x[mask], row[mask], 1)[0]
    return out


def _cv_rows(matrix):
    """Row-wise coefficient of variation (ddof=1) over non-null entries."""
    out = np.full(matrix.shape[0], np.nan)
    for i in range(matrix.shape[0]):
        row = matrix[i]
        vals = row[~np.isnan(row)]
        if vals.size >= 2:
            mean = vals.mean()
            if mean > 0:
                out[i] = vals.std(ddof=1) / mean
    return out


def _feature_injury_concentration(df):
    req = ["inj_max_days_s1", "inj_days_out_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    num = _numeric(df, "inj_max_days_s1")
    den = _numeric(df, "inj_days_out_s1")
    valid = num.notna() & den.notna() & (den > 0)
    out = _nan_series(df)
    out[valid] = num[valid] / den[valid]
    return out


def _feature_cross_flank_balance(df):
    req = ["Crosses from left flank per 90_s1", "Crosses from right flank per 90_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    L = _numeric(df, req[0])
    R = _numeric(df, req[1])
    total = L + R
    valid = L.notna() & R.notna() & (total > 0)
    out = _nan_series(df)
    out[valid] = np.minimum(L[valid], R[valid]) / total[valid]
    return out


def _feature_fouls_cv(df):
    ks = [1, 2, 3, 4, 5]
    cols = [f"Fouls suffered per 90_s{k}" for k in ks]
    if not _has_columns(df, cols):
        return _nan_series(df)
    matrix = np.column_stack([_numeric(df, c).values for c in cols])
    return pd.Series(_cv_rows(matrix), index=df.index, dtype=float)


def _feature_long_pass_slope(df):
    ks = [1, 2, 3, 4, 5]
    cols = [f"Average long pass length, m_s{k}" for k in ks]
    if not _has_columns(df, cols):
        return _nan_series(df)
    matrix = np.column_stack([_numeric(df, c).values for c in cols])
    return pd.Series(_slope_rows(matrix, ks), index=df.index, dtype=float)


def _feature_defensive_slope(df):
    ks = [1, 2, 3, 4, 5]
    cols = [f"Defensive duels per 90_s{k}" for k in ks]
    if not _has_columns(df, cols):
        return _nan_series(df)
    matrix = np.column_stack([_numeric(df, c).values for c in cols])
    return pd.Series(_slope_rows(matrix, ks), index=df.index, dtype=float)


def _feature_through_pass_slope(df):
    ks = [1, 2, 3, 4, 5]
    acc_cols = [f"Accurate through passes, %_s{k}" for k in ks]
    vol_cols = [f"Through passes per 90_s{k}" for k in ks]
    if not _has_columns(df, acc_cols + vol_cols):
        return _nan_series(df)
    acc = np.column_stack([_numeric(df, c).values for c in acc_cols])
    vol = np.column_stack([_numeric(df, c).values for c in vol_cols])
    # Only keep slots where both accuracy and volume are observed
    acc = np.where(np.isnan(vol), np.nan, acc)
    return pd.Series(_slope_rows(acc, ks), index=df.index, dtype=float)


def _feature_xg_per_shot(df):
    req = ["xG per 90_s1", "Shots per 90_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    xg = _numeric(df, req[0])
    shots = _numeric(df, req[1])
    valid = xg.notna() & shots.notna() & (shots > 0)
    out = _nan_series(df)
    out[valid] = xg[valid] / shots[valid]
    return out


def _feature_aerial_slope(df):
    ks = [1, 2, 3, 4, 5]
    cols = [f"Aerial duels won, %_s{k}" for k in ks]
    if not _has_columns(df, cols):
        return _nan_series(df)
    matrix = np.column_stack([_numeric(df, c).values for c in cols])
    return pd.Series(_slope_rows(matrix, ks), index=df.index, dtype=float)


def _feature_penalty_goal_share(df):
    req = ["Goals per 90_s1", "Non-penalty goals per 90_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    goals = _numeric(df, req[0])
    np_goals = _numeric(df, req[1])
    valid = goals.notna() & np_goals.notna() & (goals > 0)
    out = _nan_series(df)
    out[valid] = (goals[valid] - np_goals[valid]) / goals[valid]
    return out


def _feature_dribble_slope(df):
    ks = [1, 2, 3, 4, 5]
    cols = [f"Dribbles per 90_s{k}" for k in ks]
    if not _has_columns(df, cols):
        return _nan_series(df)
    matrix = np.column_stack([_numeric(df, c).values for c in cols])
    return pd.Series(_slope_rows(matrix, ks), index=df.index, dtype=float)


def derive_features(df):
    builders = {
        "injury_concentration_s1": _feature_injury_concentration,
        "cross_flank_balance_s1": _feature_cross_flank_balance,
        "fouls_suffered_cv_obs": _feature_fouls_cv,
        "long_pass_length_trend_slope_obs": _feature_long_pass_slope,
        "defensive_workload_trend_slope_obs": _feature_defensive_slope,
        "through_pass_accuracy_trend_slope_obs": _feature_through_pass_slope,
        "xg_per_shot_s1": _feature_xg_per_shot,
        "aerial_duel_win_trend_slope_obs": _feature_aerial_slope,
        "penalty_goal_share_s1": _feature_penalty_goal_share,
        "dribble_volume_trend_slope_obs": _feature_dribble_slope,
    }
    result = pd.DataFrame(index=df.index)
    for name in _FEATURE_NAMES:
        result[name] = builders[name](df).astype(float)
    return result