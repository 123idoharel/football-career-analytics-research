def _norm(name):
    return " ".join(str(name).strip().lower().split())


def _col_map(df):
    return {_norm(c): c for c in df.columns}


def _resolve(df, name):
    return _col_map(df).get(_norm(name))


def _has_all(df, cols):
    cmap = _col_map(df)
    return all(_norm(c) in cmap for c in cols)


def _numeric_by_name(df, name):
    actual = _resolve(df, name)
    if actual is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[actual], errors="coerce").astype(float)


def _slot_cols(base, n_slots=5):
    return [f"{base}_s{k}" for k in range(1, n_slots + 1)]


def _slot_matrix(df, cols):
    return np.column_stack([_numeric_by_name(df, c).values for c in cols])


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _ratio_of_means(df, num_base, den_base):
    num_cols = _slot_cols(num_base)
    den_cols = _slot_cols(den_base)
    if not (_has_all(df, num_cols) and _has_all(df, den_cols)):
        return _nan_series(df)
    A = _slot_matrix(df, num_cols)
    B = _slot_matrix(df, den_cols)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        both = ~np.isnan(A[i]) & ~np.isnan(B[i])
        if not both.any():
            continue
        X = A[i, both].mean()
        Y = B[i, both].mean()
        if Y > 0:
            out[i] = X / Y
    return pd.Series(out, index=df.index)


def _slope_feature(df, base):
    cols = _slot_cols(base)
    if not _has_all(df, cols):
        return _nan_series(df)
    M = _slot_matrix(df, cols)
    ks = np.arange(1, M.shape[1] + 1, dtype=float)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        m = ~np.isnan(M[i])
        if m.sum() < 2:
            continue
        t = -ks[m]
        out[i] = np.polyfit(t, M[i, m], 1)[0]
    return pd.Series(out, index=df.index)


def _xg_per_shot_career_ratio(df):
    return _ratio_of_means(df, "xG per 90", "Shots per 90")


def _tier_adjusted_creation_output(df):
    required = ["xG per 90_s1", "xA per 90_s1", "tier_s1", "tier_d"]
    if not _has_all(df, required):
        return _nan_series(df)
    xg = _numeric_by_name(df, "xG per 90_s1")
    xa = _numeric_by_name(df, "xA per 90_s1")
    tier_s1 = _numeric_by_name(df, "tier_s1")
    tier_d = _numeric_by_name(df, "tier_d")
    tier_d_safe = tier_d.where(tier_d > 0)
    return (xg + xa) * (tier_s1 / tier_d_safe)


def _open_play_goal_cv(df):
    cols = _slot_cols("Non-penalty goals per 90")
    if not _has_all(df, cols):
        return _nan_series(df)
    M = _slot_matrix(df, cols)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        vals = M[i, ~np.isnan(M[i])]
        if vals.size < 2:
            continue
        m = vals.mean()
        if m > 0:
            out[i] = vals.std(ddof=1) / m
    return pd.Series(out, index=df.index)


def _box_touch_trend_slope(df):
    return _slope_feature(df, "Touches in box per 90")


def _shot_volume_gap_from_peak(df):
    cols = _slot_cols("Shots per 90")
    if not _has_all(df, cols):
        return _nan_series(df)
    M = _slot_matrix(df, cols)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        if np.isnan(M[i, 0]):
            continue
        out[i] = np.nanmax(M[i]) - M[i, 0]
    return pd.Series(out, index=df.index)


def _progressive_runs_trend_slope(df):
    return _slope_feature(df, "Progressive runs per 90")


def _pressing_defensive_wins_per90_mean(df):
    a_cols = _slot_cols("Defensive duels per 90")
    b_cols = _slot_cols("Defensive duels won, %")
    if not (_has_all(df, a_cols) and _has_all(df, b_cols)):
        return _nan_series(df)
    A = _slot_matrix(df, a_cols)
    B = _slot_matrix(df, b_cols)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        both = ~np.isnan(A[i]) & ~np.isnan(B[i])
        if not both.any():
            continue
        out[i] = (A[i, both] * B[i, both] / 100.0).mean()
    return pd.Series(out, index=df.index)


def _xa_per_key_pass_career(df):
    return _ratio_of_means(df, "xA per 90", "Key passes per 90")


def _minutes_per_appearance_career(df):
    min_cols = _slot_cols("minutes")
    mat_cols = _slot_cols("matches")
    if not (_has_all(df, min_cols) and _has_all(df, mat_cols)):
        return _nan_series(df)
    MIN = _slot_matrix(df, min_cols)
    MAT = _slot_matrix(df, mat_cols)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        both = ~np.isnan(MIN[i]) & ~np.isnan(MAT[i])
        if not both.any():
            continue
        matches_sum = MAT[i, both].sum()
        if matches_sum == 0:
            continue
        out[i] = MIN[i, both].sum() / matches_sum
    return pd.Series(out, index=df.index)


def _dribble_success_trend_slope(df):
    return _slope_feature(df, "Successful dribbles, %")


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["xg_per_shot_career_ratio"] = _xg_per_shot_career_ratio(df)
    out["tier_adjusted_creation_output"] = _tier_adjusted_creation_output(df)
    out["open_play_goal_cv"] = _open_play_goal_cv(df)
    out["box_touch_trend_slope"] = _box_touch_trend_slope(df)
    out["shot_volume_gap_from_peak"] = _shot_volume_gap_from_peak(df)
    out["progressive_runs_trend_slope"] = _progressive_runs_trend_slope(df)
    out["pressing_defensive_wins_per90_mean"] = _pressing_defensive_wins_per90_mean(df)
    out["xa_per_key_pass_career"] = _xa_per_key_pass_career(df)
    out["minutes_per_appearance_career"] = _minutes_per_appearance_career(df)
    out["dribble_success_trend_slope"] = _dribble_success_trend_slope(df)
    return out