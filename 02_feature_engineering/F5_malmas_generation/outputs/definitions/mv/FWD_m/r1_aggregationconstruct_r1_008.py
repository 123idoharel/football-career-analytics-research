def _get_numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_all_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numerator, denominator):
    denom = denominator.replace(0, np.nan)
    return numerator / denom


def _slot_columns(df, base):
    prefix = base + "_s"
    slots = {}
    for col in df.columns:
        if isinstance(col, str) and col.startswith(prefix):
            tail = col[len(prefix):]
            if tail.isdigit() and int(tail) >= 1:
                slots[int(tail)] = col
    return dict(sorted(slots.items()))


def _slot_matrix(df, base):
    slots = _slot_columns(df, base)
    if not slots:
        return None
    data = {}
    for k, col in slots.items():
        data[k] = pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.DataFrame(data, index=df.index)


def _workload_cv(df):
    mat = _slot_matrix(df, "minutes")
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    count = mat.notna().sum(axis=1)
    mean = mat.mean(axis=1, skipna=True)
    std = mat.std(axis=1, ddof=0, skipna=True)
    valid = (count >= 2) & (mean != 0)
    cv = _safe_divide(std, mean)
    return cv.where(valid)


def _goal_trend_slope(df):
    mat = _slot_matrix(df, "Non-penalty goals per 90")
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    n = pd.Series(0.0, index=df.index)
    sx = pd.Series(0.0, index=df.index)
    sy = pd.Series(0.0, index=df.index)
    sxx = pd.Series(0.0, index=df.index)
    sxy = pd.Series(0.0, index=df.index)
    for k in mat.columns:
        y = mat[k]
        mask = y.notna()
        x = -float(k)
        n = n + mask.astype(float)
        sx = sx + mask.astype(float) * x
        sy = sy + y.fillna(0.0)
        sxx = sxx + mask.astype(float) * (x * x)
        sxy = sxy + y.fillna(0.0) * x
    denom = n * sxx - sx * sx
    numer = n * sxy - sx * sy
    slope = _safe_divide(numer, denom)
    valid = (n >= 2) & (denom != 0)
    return slope.where(valid)


def build_derived_features(df):
    out = {}

    # 1. box_finishing_efficiency_s1
    base = ["Non-penalty goals per 90", "Touches in box per 90"]
    if _has_all_columns(df, [b + "_s1" for b in base]):
        g = _get_numeric_series(df, base[0] + "_s1")
        t = _get_numeric_series(df, base[1] + "_s1")
        out["box_finishing_efficiency_s1"] = _safe_divide(g, t)
    else:
        out["box_finishing_efficiency_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 2. successful_through_passes_per_90_s1
    tp = _get_numeric_series(df, "Through passes per 90_s1")
    acc = _get_numeric_series(df, "Accurate through passes, %_s1")
    out["successful_through_passes_per_90_s1"] = tp * acc / 100.0

    # 3. market_value_per_expected_goal_s1
    mv = _get_numeric_series(df, "mv_season_end_eur_s1")
    xg = _get_numeric_series(df, "xG per 90_s1")
    mins = _get_numeric_series(df, "minutes_s1")
    expected_units = xg * mins / 90.0
    out["market_value_per_expected_goal_s1"] = _safe_divide(mv, expected_units)

    # 4. hold_up_index_s1
    rl = _get_numeric_series(df, "Received long passes per 90_s1")
    od = _get_numeric_series(df, "Offensive duels won, %_s1")
    out["hold_up_index_s1"] = rl * od / 100.0

    # 5. pressing_duel_wins_per_90_s1
    dd = _get_numeric_series(df, "Defensive duels per 90_s1")
    ddw = _get_numeric_series(df, "Defensive duels won, %_s1")
    out["pressing_duel_wins_per_90_s1"] = dd * ddw / 100.0

    # 6. workload_cv_history
    out["workload_cv_history"] = _workload_cv(df)

    # 7. non_penalty_goals_trend_slope_history
    out["non_penalty_goals_trend_slope_history"] = _goal_trend_slope(df)

    # 8. shots_on_target_volume_s1
    spg = _get_numeric_series(df, "Shots per 90_s1")
    sot = _get_numeric_series(df, "Shots on target, %_s1")
    out["shots_on_target_volume_s1"] = spg * sot / 100.0

    return pd.DataFrame(out, index=df.index)