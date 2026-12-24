def _slot_series(df, base, k):
    col = f"{base}_s{k}"
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _row_mean(series_list, index):
    if not series_list:
        return pd.Series(np.nan, index=index, dtype="float64")
    stacked = pd.concat(series_list, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _product_history_mean(df, base_a, base_b, slots=range(1, 6), scale=100.0):
    vals = []
    for k in slots:
        a = _slot_series(df, base_a, k)
        b = _slot_series(df, base_b, k)
        vals.append(a * b / scale)
    return _row_mean(vals, df.index)


def _final_third_completed_per90_history_mean(df):
    return _product_history_mean(
        df,
        "Passes to final third per 90",
        "Accurate passes to final third, %",
    ).rename("final_third_completed_per90_history_mean")


def _forward_pass_share_history_mean(df):
    shares = []
    for k in range(1, 6):
        fwd = _slot_series(df, "Forward passes per 90", k)
        total = _slot_series(df, "Passes per 90", k)
        total_pos = total.where(total > 0)
        shares.append(fwd / total_pos)
    return _row_mean(shares, df.index).rename("forward_pass_share_history_mean")


def _box_entry_completed_per90_history_mean(df):
    return _product_history_mean(
        df,
        "Passes to penalty area per 90",
        "Accurate passes to penalty area, %",
    ).rename("box_entry_completed_per90_history_mean")


def _vertical_pass_completed_per90_history_mean(df):
    return _product_history_mean(
        df,
        "Vertical passes per 90",
        "Accurate vertical passes, %",
    ).rename("vertical_pass_completed_per90_history_mean")


def _vertical_passes_s1_vs_history_gap(df):
    s1 = _slot_series(df, "Vertical passes per 90", 1)
    older = _row_mean(
        [_slot_series(df, "Vertical passes per 90", k) for k in range(2, 6)],
        df.index,
    )
    return (s1 - older).rename("vertical_passes_s1_vs_history_gap")


def _box_touch_trend_slope(df):
    slots = list(range(1, 6))
    T = -np.array(slots, dtype="float64")
    Y = np.column_stack(
        [_slot_series(df, "Touches in box per 90", k).to_numpy(dtype="float64") for k in slots]
    )
    M = (~np.isnan(Y)).astype("float64")
    Y0 = np.nan_to_num(Y, nan=0.0)

    n = M.sum(axis=1)
    n_safe = np.where(n > 0, n, np.nan)

    tbar = (M * T).sum(axis=1) / n_safe
    ybar = (M * Y0).sum(axis=1) / n_safe

    dt = T[None, :] - tbar[:, None]
    dy = Y0 - ybar[:, None]

    cov = (M * dt * dy).sum(axis=1)
    var = (M * dt ** 2).sum(axis=1)

    var_safe = np.where(var > 0, var, np.nan)
    slope = cov / var_safe
    slope = np.where(n >= 2, slope, np.nan)

    return pd.Series(slope, index=df.index, dtype="float64").rename("box_touch_trend_slope")


def _xg_per_shot_history_mean(df):
    vals = []
    for k in range(1, 6):
        xg = _slot_series(df, "xG per 90", k)
        shots = _slot_series(df, "Shots per 90", k)
        shots_pos = shots.where(shots > 0)
        vals.append(xg / shots_pos)
    return _row_mean(vals, df.index).rename("xg_per_shot_history_mean")


def _defensive_actions_success_per90_history_mean(df):
    vals = [_slot_series(df, "Successful defensive actions per 90", k) for k in range(1, 6)]
    return _row_mean(vals, df.index).rename("defensive_actions_success_per90_history_mean")


def compute_derived_features(df):
    required_bases = [
        "Passes to final third per 90",
        "Accurate passes to final third, %",
        "Forward passes per 90",
        "Passes per 90",
        "Passes to penalty area per 90",
        "Accurate passes to penalty area, %",
        "Vertical passes per 90",
        "Accurate vertical passes, %",
        "Touches in box per 90",
        "xG per 90",
        "Shots per 90",
        "Successful defensive actions per 90",
    ]
    # Existence of base columns is checked per slot inside the helpers;
    # missing slot columns yield NaN rather than raising an error.
    _present = {b for b in required_bases if any(
        f"{b}_s{k}" in df.columns for k in range(1, 6)
    )}

    parts = [
        _final_third_completed_per90_history_mean(df),
        _forward_pass_share_history_mean(df),
        _box_entry_completed_per90_history_mean(df),
        _vertical_pass_completed_per90_history_mean(df),
        _vertical_passes_s1_vs_history_gap(df),
        _box_touch_trend_slope(df),
        _xg_per_shot_history_mean(df),
        _defensive_actions_success_per90_history_mean(df),
    ]
    out = pd.concat(parts, axis=1)
    out.index = df.index
    return out