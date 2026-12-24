def _get_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, base, n_slots=5):
    cols = [_get_col(df, f"{base}_s{k}").values for k in range(1, n_slots + 1)]
    return np.column_stack(cols) if len(df) > 0 else np.empty((0, n_slots))


def _ratio_of_means(df, num_base, den_base):
    A = _slot_matrix(df, num_base)
    B = _slot_matrix(df, den_base)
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
    M = _slot_matrix(df, base)
    ks = np.arange(1, M.shape[1] + 1)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        m = ~np.isnan(M[i])
        if m.sum() < 2:
            continue
        t = -ks[m].astype(float)
        out[i] = np.polyfit(t, M[i, m], 1)[0]
    return pd.Series(out, index=df.index)


def _xg_per_shot_career_ratio(df):
    return _ratio_of_means(df, "xG per 90", "Shots per 90")


def _tier_adjusted_creation_output(df):
    xg = _get_col(df, "xG per 90_s1")
    xa = _get_col(df, "xA per 90_s1")
    tier_s1 = _get_col(df, "tier_s1")
    tier_d = _get_col(df, "tier_d")
    tier_d_safe = tier_d.where(tier_d > 0)
    return (xg + xa) * (tier_s1 / tier_d_safe)


def _open_play_goal_cv(df):
    M = _slot_matrix(df, "Non-penalty goals per 90")
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        vals = M[i, ~np.isnan(M[i])]
        if vals.size < 2:
            continue
        m = vals.mean()
        s = vals.std(ddof=1)
        if m > 0:
            out[i] = s / m
    return pd.Series(out, index=df.index)


def _box_touch_trend_slope(df):
    return _slope_feature(df, "Touches in box per 90")


def _shot_volume_gap_from_peak(df):
    M = _slot_matrix(df, "Shots per 90")
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        s1 = M[i, 0]
        if np.isnan(s1):
            continue
        peak = np.nanmax(M[i])  # s1 is observed, so at least one value exists
        out[i] = peak - s1
    return pd.Series(out, index=df.index)


def _progressive_runs_trend_slope(df):
    return _slope_feature(df, "Progressive runs per 90")


def _pressing_defensive_wins_per90_mean(df):
    A = _slot_matrix(df, "Defensive duels per 90")
    B = _slot_matrix(df, "Defensive duels won, %")
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        both = ~np.isnan(A[i]) & ~np.isnan(B[i])
        if not both.any():
            continue
        vals = A[i, both] * B[i, both] / 100.0
        out[i] = vals.mean()
    return pd.Series(out, index=df.index)


def _xa_per_key_pass_career(df):
    return _ratio_of_means(df, "xA per 90", "Key passes per 90")


def _minutes_per_appearance_career(df):
    MIN = _slot_matrix(df, "minutes")
    MAT = _slot_matrix(df, "matches")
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
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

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