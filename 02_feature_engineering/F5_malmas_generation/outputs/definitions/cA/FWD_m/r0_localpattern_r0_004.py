SLOTS_ALL = [1, 2, 3, 4, 5]
SLOTS_BOX_PASS = [1, 2, 3]


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_frame(df, template, slots):
    data = {}
    for k in slots:
        c = template.format(k=k)
        if c in df.columns:
            data[k] = pd.to_numeric(df[c], errors="coerce").astype("float64")
        else:
            data[k] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(data, index=df.index)


def _row_slope(y, t):
    mask = ~np.isnan(y)
    if mask.sum() < 2:
        return np.nan
    tt = t[mask]
    yy = y[mask]
    if np.ptp(tt) == 0:
        return np.nan
    coef = np.polyfit(tt, yy, 1)
    return float(coef[0])


def _observed_slope(frame, slots):
    t = -np.asarray(slots, dtype=float)
    values = frame.to_numpy(dtype=float)
    out = np.array([_row_slope(values[i], t) for i in range(values.shape[0])], dtype=float)
    return pd.Series(out, index=frame.index, dtype="float64")


def _xg_trend_slope(df):
    cols = [f"xG per 90_s{k}" for k in SLOTS_ALL]
    if not _all_present(df, cols):
        return _nan_series(df)
    frame = _slot_frame(df, "xG per 90_s{k}", SLOTS_ALL)
    return _observed_slope(frame, SLOTS_ALL)


def _finishing_overperformance(df):
    cols = ["Non-penalty goals per 90_s1", "xG per 90_s1"]
    if not _all_present(df, cols):
        return _nan_series(df)
    a = pd.to_numeric(df["Non-penalty goals per 90_s1"], errors="coerce").astype("float64")
    b = pd.to_numeric(df["xG per 90_s1"], errors="coerce").astype("float64")
    return a - b


def _tier_adjusted_xa(df):
    cols = ["xA per 90_s1", "tier_s1"]
    if not _all_present(df, cols):
        return _nan_series(df)
    xa = pd.to_numeric(df["xA per 90_s1"], errors="coerce").astype("float64")
    tier = pd.to_numeric(df["tier_s1"], errors="coerce").astype("float64")
    return xa * tier


def _shot_volume_cv(df):
    cols = [f"Shots per 90_s{k}" for k in SLOTS_ALL]
    if not _all_present(df, cols):
        return _nan_series(df)
    frame = _slot_frame(df, "Shots per 90_s{k}", SLOTS_ALL)
    obs_count = frame.notna().sum(axis=1)
    mean = frame.mean(axis=1)
    std = frame.std(axis=1, ddof=1)
    valid = (obs_count >= 2) & (mean > 0)
    result = std.where(valid) / mean.where(valid)
    return result.astype("float64")


def _attacking_actions_peak(df):
    cols = [f"Successful attacking actions per 90_s{k}" for k in SLOTS_ALL]
    if not _all_present(df, cols):
        return _nan_series(df)
    frame = _slot_frame(df, "Successful attacking actions per 90_s{k}", SLOTS_ALL)
    return frame.max(axis=1).astype("float64")


def _share_of_full_seasons(df):
    cols = [f"minutes_s{k}" for k in SLOTS_ALL]
    if not _all_present(df, cols):
        return _nan_series(df)
    frame = _slot_frame(df, "minutes_s{k}", SLOTS_ALL)
    observed = frame.notna().sum(axis=1)
    full = (frame >= 1000).sum(axis=1)
    result = full.astype("float64") / observed.where(observed > 0)
    return result.astype("float64")


def _mean_injury_days_out(df):
    cols = [f"inj_days_out_s{k}" for k in SLOTS_ALL]
    if not _all_present(df, cols):
        return _nan_series(df)
    frame = _slot_frame(df, "inj_days_out_s{k}", SLOTS_ALL)
    return frame.mean(axis=1).astype("float64")


def _box_arrival_delta(df):
    cols = ["Touches in box per 90_s1", "Touches in box per 90_s2"]
    if not _all_present(df, cols):
        return _nan_series(df)
    a = pd.to_numeric(df["Touches in box per 90_s1"], errors="coerce").astype("float64")
    b = pd.to_numeric(df["Touches in box per 90_s2"], errors="coerce").astype("float64")
    return a - b


def _valuation_to_peak_fee_ratio(df):
    cols = ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1"]
    if not _all_present(df, cols):
        return _nan_series(df)
    mv = pd.to_numeric(df["mv_start_eur_s1"], errors="coerce").astype("float64")
    fee = pd.to_numeric(df["tm_prior_max_fee_eur_s1"], errors="coerce").astype("float64")
    valid = (mv > 0) & (fee > 0)
    ratio = mv.where(valid) / fee.where(valid)
    return np.log(ratio).astype("float64")


def _box_pass_accuracy_trend(df):
    cols = [f"Accurate passes to penalty area, %_s{k}" for k in SLOTS_BOX_PASS]
    if not _all_present(df, cols):
        return _nan_series(df)
    frame = _slot_frame(df, "Accurate passes to penalty area, %_s{k}", SLOTS_BOX_PASS)
    return _observed_slope(frame, SLOTS_BOX_PASS)


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result["xg_trend_slope_observed"] = _xg_trend_slope(df)
    result["finishing_overperformance_s1"] = _finishing_overperformance(df)
    result["tier_adjusted_xa_s1"] = _tier_adjusted_xa(df)
    result["shot_volume_cv_observed"] = _shot_volume_cv(df)
    result["attacking_actions_peak_observed"] = _attacking_actions_peak(df)
    result["share_of_full_seasons_observed"] = _share_of_full_seasons(df)
    result["mean_injury_days_out_observed"] = _mean_injury_days_out(df)
    result["box_arrival_delta_s1_s2"] = _box_arrival_delta(df)
    result["valuation_to_peak_fee_ratio_s1"] = _valuation_to_peak_fee_ratio(df)
    result["box_pass_accuracy_trend_observed"] = _box_pass_accuracy_trend(df)
    return result