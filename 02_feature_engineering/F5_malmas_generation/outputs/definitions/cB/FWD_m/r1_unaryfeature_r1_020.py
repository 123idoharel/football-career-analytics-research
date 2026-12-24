SLOT_INDEXES = [1, 2, 3, 4, 5]
SLOT_RECENCY = np.array([-float(k) for k in SLOT_INDEXES])


def _numeric_column(df, col):
    if col not in df.columns:
        return np.full(len(df), np.nan, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _slot_matrix(df, base):
    cols = [f"{base}_s{k}" for k in SLOT_INDEXES]
    Y = np.column_stack([_numeric_column(df, c) for c in cols])
    M = ~np.isnan(Y)
    return Y, M


def _safe_divide(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    out = np.full(num.shape, np.nan, dtype=float)
    valid = (~np.isnan(num)) & (~np.isnan(den)) & (den != 0)
    np.divide(num, den, out=out, where=valid)
    return out


def _all_base_present(df, base_columns):
    return all(c in df.columns for c in base_columns)


def _trend_slope(df):
    base = "Shots per 90"
    if not any(f"{base}_s{k}" in df.columns for k in SLOT_INDEXES):
        return np.full(len(df), np.nan)
    Y, M = _slot_matrix(df, base)
    x = SLOT_RECENCY
    n = M.sum(axis=1).astype(float)
    nn = np.where(n > 0, n, 1.0)
    Yz = np.where(M, Y, 0.0)
    xbar = (M * x).sum(axis=1) / nn
    ybar = Yz.sum(axis=1) / nn
    dx = np.where(M, x[None, :] - xbar[:, None], 0.0)
    dy = np.where(M, Yz - ybar[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)
    valid = (n >= 2) & (var > 0)
    out = np.full(len(df), np.nan, dtype=float)
    np.divide(cov, var, out=out, where=valid)
    return out


def _box_touch_mean(df):
    base = "Touches in box per 90"
    if not any(f"{base}_s{k}" in df.columns for k in SLOT_INDEXES):
        return np.full(len(df), np.nan)
    Y, M = _slot_matrix(df, base)
    n = M.sum(axis=1).astype(float)
    total = np.where(M, Y, 0.0).sum(axis=1)
    out = np.full(len(df), np.nan, dtype=float)
    np.divide(total, n, out=out, where=n >= 1)
    return out


def _attacking_peak_ratio_s1(df):
    base = "Successful attacking actions per 90"
    if not any(f"{base}_s{k}" in df.columns for k in SLOT_INDEXES):
        return np.full(len(df), np.nan)
    Y, M = _slot_matrix(df, base)
    s1 = Y[:, 0]
    observed_max = np.where(M, Y, -np.inf).max(axis=1)
    observed_max = np.where(np.isfinite(observed_max), observed_max, np.nan)
    return _safe_divide(s1, observed_max)


def _top_tier_share(df):
    base = "tier"
    if not any(f"{base}_s{k}" in df.columns for k in SLOT_INDEXES):
        return np.full(len(df), np.nan)
    Y, M = _slot_matrix(df, base)
    n_obs = M.sum(axis=1).astype(float)
    n_top = (M & (Y == 1)).sum(axis=1).astype(float)
    out = np.full(len(df), np.nan, dtype=float)
    np.divide(n_top, n_obs, out=out, where=n_obs >= 1)
    return out


def _penalty_flag_s1(df):
    col = "Penalties taken_s1"
    v = _numeric_column(df, col)
    out = np.full(len(df), np.nan, dtype=float)
    present = ~np.isnan(v)
    out[present] = (v[present] > 0).astype(float)
    return out


def _aerial_win_mean(df):
    base = "Aerial duels won, %"
    if not any(f"{base}_s{k}" in df.columns for k in SLOT_INDEXES):
        return np.full(len(df), np.nan)
    Y, M = _slot_matrix(df, base)
    n = M.sum(axis=1).astype(float)
    total = np.where(M, Y, 0.0).sum(axis=1)
    out = np.full(len(df), np.nan, dtype=float)
    np.divide(total, n, out=out, where=n >= 1)
    return out


def _head_goal_share_s1(df):
    if not _all_base_present(df, ["Head goals per 90_s1", "Goals per 90_s1"]):
        return np.full(len(df), np.nan)
    head = _numeric_column(df, "Head goals per 90_s1")
    goals = _numeric_column(df, "Goals per 90_s1")
    return _safe_divide(head, goals)


def _assist_over_xa_s1(df):
    if not _all_base_present(df, ["Assists per 90_s1", "xA per 90_s1"]):
        return np.full(len(df), np.nan)
    a = _numeric_column(df, "Assists per 90_s1")
    xa = _numeric_column(df, "xA per 90_s1")
    return a - xa


def generate_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["shot_volume_trend_slope_observed"] = _trend_slope(df)
    result["box_touch_rate_mean_observed"] = _box_touch_mean(df)
    result["attacking_actions_peak_ratio_s1"] = _attacking_peak_ratio_s1(df)
    result["top_tier_share_observed"] = _top_tier_share(df)
    result["penalty_taker_flag_s1"] = _penalty_flag_s1(df)
    result["aerial_win_rate_mean_observed"] = _aerial_win_mean(df)
    result["head_goal_share_s1"] = _head_goal_share_s1(df)
    result["assist_over_xa_s1"] = _assist_over_xa_s1(df)
    return result