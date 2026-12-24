def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _slot_names(prefix, slots=range(1, 6)):
    return [f"{prefix}_s{k}" for k in slots]


def _slot_frame(df, prefix, slots=range(1, 6)):
    cols = [c for c in _slot_names(prefix, slots) if c in df.columns]
    if not cols:
        return None
    return pd.DataFrame(
        {c: _numeric(df, c) for c in cols},
        index=df.index,
    )


def _derive_xa90_mean_observed(df):
    frame = _slot_frame(df, "xA per 90")
    if frame is None:
        return _nan_series(df)
    return frame.mean(axis=1, skipna=True)


def _derive_finishing_surplus_per90_s1(df):
    cols = ["Goals per 90_s1", "xG per 90_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    return _numeric(df, cols[0]) - _numeric(df, cols[1])


def _derive_shot_quality_xg_per_shot_s1(df):
    cols = ["xG per 90_s1", "Shots per 90_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    xg = _numeric(df, cols[0])
    shots = _numeric(df, cols[1]).replace(0, np.nan)
    return xg / shots


def _derive_header_goal_share_s1(df):
    cols = ["Head goals per 90_s1", "Goals per 90_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    head = _numeric(df, cols[0])
    goals = _numeric(df, cols[1]).replace(0, np.nan)
    return head / goals


def _derive_box_touch_peak_ratio_s1(df):
    frame = _slot_frame(df, "Touches in box per 90")
    if frame is None or "Touches in box per 90_s1" not in frame.columns:
        return _nan_series(df)
    latest = frame["Touches in box per 90_s1"]
    peak = frame.max(axis=1, skipna=True).replace(0, np.nan)
    return latest / peak


def _derive_completed_box_passes_per90_mean_observed(df):
    acc_prefix = "Accurate passes to penalty area, %"
    vol_prefix = "Passes to penalty area per 90"
    products = {}
    for k in range(1, 6):
        acc_col = f"{acc_prefix}_s{k}"
        vol_col = f"{vol_prefix}_s{k}"
        if acc_col in df.columns and vol_col in df.columns:
            products[f"s{k}"] = (_numeric(df, acc_col) / 100.0) * _numeric(df, vol_col)
    if not products:
        return _nan_series(df)
    prod_frame = pd.DataFrame(products, index=df.index)
    return prod_frame.mean(axis=1, skipna=True)


def _derive_aerial_win_rate_mean_observed(df):
    frame = _slot_frame(df, "Aerial duels won, %")
    if frame is None:
        return _nan_series(df)
    return frame.mean(axis=1, skipna=True)


def _derive_club_tier_step_s1_vs_s2(df):
    cols = ["club_tier_s1", "club_tier_s2"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    return _numeric(df, "club_tier_s2") - _numeric(df, "club_tier_s1")


def _derive_progressive_passes_per90_trend_delta(df):
    prefix = "Progressive passes per 90"
    latest_col = f"{prefix}_s1"
    if latest_col not in df.columns:
        return _nan_series(df)
    other_frame = _slot_frame(df, prefix, slots=range(2, 6))
    if other_frame is None:
        return _nan_series(df)
    latest = _numeric(df, latest_col)
    baseline = other_frame.mean(axis=1, skipna=True)
    return latest - baseline


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["xa90_mean_observed"] = _derive_xa90_mean_observed(df)
    out["finishing_surplus_per90_s1"] = _derive_finishing_surplus_per90_s1(df)
    out["shot_quality_xg_per_shot_s1"] = _derive_shot_quality_xg_per_shot_s1(df)
    out["header_goal_share_s1"] = _derive_header_goal_share_s1(df)
    out["box_touch_peak_ratio_s1"] = _derive_box_touch_peak_ratio_s1(df)
    out["completed_box_passes_per90_mean_observed"] = _derive_completed_box_passes_per90_mean_observed(df)
    out["aerial_win_rate_mean_observed"] = _derive_aerial_win_rate_mean_observed(df)
    out["club_tier_step_s1_vs_s2"] = _derive_club_tier_step_s1_vs_s2(df)
    out["progressive_passes_per90_trend_delta"] = _derive_progressive_passes_per90_trend_delta(df)
    return out