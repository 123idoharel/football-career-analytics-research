def _get_numeric(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _get_matrix(df, names):
    return np.column_stack([_get_numeric(df, n) for n in names])


def _slope_observed(Y, x):
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    Y0 = np.where(M, Y, 0.0)
    n = Mf.sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    xbar = (Mf * x[None, :]).sum(axis=1) / n_safe
    ybar = Y0.sum(axis=1) / n_safe
    dx = x[None, :] - xbar[:, None]
    dy = Y0 - ybar[:, None]
    cov = (Mf * dx * dy).sum(axis=1)
    var = (Mf * dx ** 2).sum(axis=1)
    var_safe = np.where(var > 0, var, 1.0)
    slope = cov / var_safe
    slope = np.where((n >= 2) & (var > 0), slope, np.nan)
    return slope


def _peak_gap_s1(Y):
    M = ~np.isnan(Y)
    s1 = Y[:, 0]
    peak = np.where(M, Y, -np.inf).max(axis=1)
    gap = s1 - peak
    gap = np.where(M[:, 0] & np.isfinite(peak), gap, np.nan)
    return gap


def _mean_observed(D):
    valid = ~np.isnan(D)
    cnt = valid.sum(axis=1)
    total = np.where(valid, D, 0.0).sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    mean = total / cnt_safe
    return np.where(cnt > 0, mean, np.nan)


def derive_features(df):
    n_rows = len(df)
    slots = [1, 2, 3, 4, 5]
    x_recency = np.array([-k for k in slots], dtype=float)

    out = {}

    # 1. box_touch_slope_observed
    box_cols = [f"Touches in box per 90_s{k}" for k in slots]
    Y_box = _get_matrix(df, box_cols)
    out["box_touch_slope_observed"] = _slope_observed(Y_box, x_recency)

    # 2. finishing_quality_peak_gap_s1
    gc_cols = [f"Goal conversion, %_s{k}" for k in slots]
    Y_gc = _get_matrix(df, gc_cols)
    out["finishing_quality_peak_gap_s1"] = _peak_gap_s1(Y_gc)

    # 3. goals_minus_xg_per90_mean_observed
    G = _get_matrix(df, [f"Goals per 90_s{k}" for k in slots])
    XG = _get_matrix(df, [f"xG per 90_s{k}" for k in slots])
    out["goals_minus_xg_per90_mean_observed"] = _mean_observed(G - XG)

    # 4. shot_volume_trend_slope_observed
    Y_shots = _get_matrix(df, [f"Shots per 90_s{k}" for k in slots])
    out["shot_volume_trend_slope_observed"] = _slope_observed(Y_shots, x_recency)

    # 5. aerial_vs_offensive_duel_mix_s1
    aerial_s1 = _get_numeric(df, "Aerial duels won, %_s1")
    offense_s1 = _get_numeric(df, "Offensive duels won, %_s1")
    out["aerial_vs_offensive_duel_mix_s1"] = aerial_s1 - offense_s1

    # 6. dribble_success_peak_gap_s1
    Y_drib = _get_matrix(df, [f"Successful dribbles, %_s{k}" for k in slots])
    out["dribble_success_peak_gap_s1"] = _peak_gap_s1(Y_drib)

    # 7. availability_ratio_mean_observed
    minutes = _get_matrix(df, [f"minutes_s{k}" for k in slots])
    matches = _get_matrix(df, [f"matches_s{k}" for k in slots])
    denom = np.where(matches > 0, matches * 90.0, np.nan)
    ratio = minutes / denom
    out["availability_ratio_mean_observed"] = _mean_observed(ratio)

    result = pd.DataFrame(out, index=df.index)
    return result[list(out.keys())]