def _cols_present(df, cols):
    present = set(df.columns)
    return all(c in present for c in cols)


def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float).reindex(df.index)


def _numeric_frame(df, cols):
    if not _cols_present(df, cols):
        return None
    return pd.DataFrame(
        {c: _numeric_series(df, c) for c in cols},
        index=df.index,
    )


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, dtype=float, name=name)


def _resolve_first_present(df, candidates):
    present = set(df.columns)
    for c in candidates:
        if c in present:
            return c
    return None


def _club_tier_shift_vs_history(df):
    name = "club_tier_shift_vs_history"
    cols = [f"club_tier_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, cols)
    if frame is None:
        return _nan_series(df, name)
    current = frame["club_tier_s1"]
    hist_mean = frame[[f"club_tier_s{k}" for k in range(2, 6)]].mean(axis=1)
    result = hist_mean - current
    result = result.where(current.notna() & hist_mean.notna())
    return result.rename(name)


def _xg_form_vs_career_peak(df):
    name = "xg_form_vs_career_peak"
    cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, cols)
    if frame is None:
        return _nan_series(df, name)
    current = frame["xG per 90_s1"]
    peak = frame.max(axis=1)
    denom = peak.where(peak > 0)
    result = current / denom
    result = result.where(current.notna())
    return result.rename(name)


def _box_arrival_trend_slope(df):
    name = "box_arrival_trend_slope"
    cols = [f"Touches in box per 90_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, cols)
    if frame is None:
        return _nan_series(df, name)
    Y = frame.to_numpy(dtype=float)
    mask = ~np.isnan(Y)
    x = -np.arange(1, 6, dtype=float)
    n = mask.sum(axis=1).astype(float)
    n_safe = np.maximum(n, 1.0)

    Xm = np.where(mask, x[None, :], 0.0)
    mx = Xm.sum(axis=1) / n_safe
    Ym = np.where(mask, Y, 0.0)
    my = Ym.sum(axis=1) / n_safe

    dx = np.where(mask, x[None, :] - mx[:, None], 0.0)
    dy = np.where(mask, Y - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    varx = (dx * dx).sum(axis=1)

    valid = (n >= 2) & (varx > 0)
    result = np.full(Y.shape[0], np.nan, dtype=float)
    result[valid] = cov[valid] / varx[valid]
    return pd.Series(result, index=df.index, name=name)


def _aerial_duel_win_rate_pooled(df):
    name = "aerial_duel_win_rate_pooled"
    won_cols = [f"Aerial duels won, %_s{k}" for k in range(1, 6)]
    per90_cols = [f"Aerial duels per 90_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, won_cols + per90_cols)
    if frame is None:
        return _nan_series(df, name)
    W = frame[won_cols].to_numpy(dtype=float)
    D = frame[per90_cols].to_numpy(dtype=float)
    qual = ~np.isnan(W) & ~np.isnan(D)
    num = np.where(qual, (W / 100.0) * D, 0.0).sum(axis=1)
    den = np.where(qual, D, 0.0).sum(axis=1)
    valid = qual.any(axis=1) & (den != 0)
    result = np.full(W.shape[0], np.nan, dtype=float)
    result[valid] = num[valid] / den[valid]
    return pd.Series(result, index=df.index, name=name)


def _xg_per_shot_observed_mean(df):
    name = "xg_per_shot_observed_mean"
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    sh_cols = [f"Shots per 90_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, xg_cols + sh_cols)
    if frame is None:
        return _nan_series(df, name)
    xg = frame[xg_cols].to_numpy(dtype=float)
    shots = frame[sh_cols].to_numpy(dtype=float)
    valid = ~np.isnan(xg) & ~np.isnan(shots) & (shots > 0)
    shots_safe = np.where(valid, shots, 1.0)
    ratio = np.where(valid, xg / shots_safe, 0.0)
    counts = valid.sum(axis=1)
    sums = ratio.sum(axis=1)
    result = np.full(xg.shape[0], np.nan, dtype=float)
    ok = counts > 0
    result[ok] = sums[ok] / counts[ok]
    return pd.Series(result, index=df.index, name=name)


def _penalty_area_pass_accuracy_mean(df):
    name = "penalty_area_pass_accuracy_mean"
    cols = [f"Accurate passes to penalty area, %_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, cols)
    if frame is None:
        return _nan_series(df, name)
    return frame.mean(axis=1).rename(name)


def _age_distance_from_peak(df):
    name = "age_distance_from_peak"
    col = _resolve_first_present(df, ["age_s1", "age"])
    if col is None:
        return _nan_series(df, name)
    age = _numeric_series(df, col)
    return (age - 27).abs().rename(name)


def _goal_conversion_dispersion(df):
    name = "goal_conversion_dispersion"
    cols = [f"Goal conversion, %_s{k}" for k in range(1, 6)]
    frame = _numeric_frame(df, cols)
    if frame is None:
        return _nan_series(df, name)
    std = frame.std(axis=1, ddof=0)
    count = frame.count(axis=1)
    return std.where(count >= 2).rename(name)


def _paid_move_share_latest(df):
    name = "paid_move_share_latest"
    cols = ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]
    frame = _numeric_frame(df, cols)
    if frame is None:
        return _nan_series(df, name)
    paid = frame["tm_prior_paid_transfer_count_s1"]
    moves = frame["tm_prior_move_count_s1"]
    moves_safe = moves.where(moves > 0)
    result = paid / moves_safe
    result = result.where(paid.notna() & (moves > 0))
    return result.rename(name)


def create_derived_features(df):
    parts = [
        _club_tier_shift_vs_history(df),
        _xg_form_vs_career_peak(df),
        _box_arrival_trend_slope(df),
        _aerial_duel_win_rate_pooled(df),
        _xg_per_shot_observed_mean(df),
        _penalty_area_pass_accuracy_mean(df),
        _age_distance_from_peak(df),
        _goal_conversion_dispersion(df),
        _paid_move_share_latest(df),
    ]
    out = pd.concat(parts, axis=1)
    out.index = df.index
    return out