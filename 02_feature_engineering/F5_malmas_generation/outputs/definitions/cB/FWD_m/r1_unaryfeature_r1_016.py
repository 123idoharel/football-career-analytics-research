def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _slot_cols(df, prefix, slots):
    return [f"{prefix}_s{k}" for k in slots if f"{prefix}_s{k}" in df.columns]


def _row_mean(df, prefix, slots=range(1, 6)):
    cols = _slot_cols(df, prefix, slots)
    if not cols:
        return _nan_series(df)
    block = pd.DataFrame({c: _num(df, c) for c in cols}, index=df.index)
    return block.mean(axis=1, skipna=True)


def _ratio_guarded(num, den):
    den = den.where(den != 0)
    return num / den


def _xa90_mean(df):
    return _row_mean(df, "xA per 90")


def _finishing_surplus(df):
    if not _has_cols(df, ["Goals per 90_s1", "xG per 90_s1"]):
        return _nan_series(df)
    return _num(df, "Goals per 90_s1") - _num(df, "xG per 90_s1")


def _xg_per_shot(df):
    if not _has_cols(df, ["xG per 90_s1", "Shots per 90_s1"]):
        return _nan_series(df)
    return _ratio_guarded(_num(df, "xG per 90_s1"), _num(df, "Shots per 90_s1"))


def _header_share(df):
    if not _has_cols(df, ["Head goals per 90_s1", "Goals per 90_s1"]):
        return _nan_series(df)
    return _ratio_guarded(_num(df, "Head goals per 90_s1"), _num(df, "Goals per 90_s1"))


def _box_touch_peak_ratio(df):
    prefix = "Touches in box per 90"
    if f"{prefix}_s1" not in df.columns:
        return _nan_series(df)
    cols = _slot_cols(df, prefix, range(1, 6))
    block = pd.DataFrame({c: _num(df, c) for c in cols}, index=df.index)
    peak = block.max(axis=1, skipna=True)
    return _ratio_guarded(_num(df, f"{prefix}_s1"), peak)


def _completed_box_passes(df):
    acc_p = "Accurate passes to penalty area, %"
    vol_p = "Passes to penalty area per 90"
    parts = {}
    for k in range(1, 6):
        a = f"{acc_p}_s{k}"
        v = f"{vol_p}_s{k}"
        if a in df.columns and v in df.columns:
            parts[k] = (_num(df, a) / 100.0) * _num(df, v)
    if not parts:
        return _nan_series(df)
    return pd.DataFrame(parts, index=df.index).mean(axis=1, skipna=True)


def _aerial_win_rate(df):
    return _row_mean(df, "Aerial duels won, %")


def _club_tier_step(df):
    if not _has_cols(df, ["club_tier_s1", "club_tier_s2"]):
        return _nan_series(df)
    return _num(df, "club_tier_s2") - _num(df, "club_tier_s1")


def _progressive_trend(df):
    prefix = "Progressive passes per 90"
    if f"{prefix}_s1" not in df.columns:
        return _nan_series(df)
    baseline_cols = _slot_cols(df, prefix, range(2, 6))
    if not baseline_cols:
        return _nan_series(df)
    baseline = pd.DataFrame(
        {c: _num(df, c) for c in baseline_cols}, index=df.index
    ).mean(axis=1, skipna=True)
    return _num(df, f"{prefix}_s1") - baseline


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result["xa90_mean_observed"] = _xa90_mean(df)
    result["finishing_surplus_per90_s1"] = _finishing_surplus(df)
    result["shot_quality_xg_per_shot_s1"] = _xg_per_shot(df)
    result["header_goal_share_s1"] = _header_share(df)
    result["box_touch_peak_ratio_s1"] = _box_touch_peak_ratio(df)
    result["completed_box_passes_per90_mean_observed"] = _completed_box_passes(df)
    result["aerial_win_rate_mean_observed"] = _aerial_win_rate(df)
    result["club_tier_step_s1_vs_s2"] = _club_tier_step(df)
    result["progressive_passes_per90_trend_delta"] = _progressive_trend(df)
    return result