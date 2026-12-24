def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_float_series(df, name):
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_names(base, n_slots=5):
    return [f"{base}_s{k}" for k in range(1, n_slots + 1)]


def _slot_matrix(df, base, n_slots=5):
    names = _slot_names(base, n_slots)
    if not _has_columns(df, names):
        return None
    return pd.DataFrame({k: _to_float_series(df, n) for k, n in zip(range(1, n_slots + 1), names)},
                        index=df.index)


def _row_mean_observed(df, base):
    slots = _slot_matrix(df, base)
    if slots is None:
        return _nan_series(df)
    return slots.mean(axis=1, skipna=True)


def _progressive_runs_slope(df, base):
    slots = _slot_matrix(df, base)
    if slots is None:
        return _nan_series(df)
    Y = slots.to_numpy(dtype=float)
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    x = -np.arange(1, Y.shape[1] + 1, dtype=float)

    cnt = M.sum(axis=1).astype(float)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)

    xbar = (M * x).sum(axis=1) / cnt_safe
    ybar = Y0.sum(axis=1) / cnt_safe

    dx = x[None, :] - xbar[:, None]
    dy = Y0 - ybar[:, None]

    Sxy = (M * dx * dy).sum(axis=1)
    Sxx = (M * dx ** 2).sum(axis=1)

    valid = (cnt >= 2) & (Sxx > 0)
    Sxx_safe = np.where(Sxx > 0, Sxx, 1.0)
    slope = np.where(valid, Sxy / Sxx_safe, np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _shots_on_target_per90_mean(df):
    shots = _slot_matrix(df, "Shots per 90")
    pct = _slot_matrix(df, "Shots on target, %")
    if shots is None or pct is None:
        return _nan_series(df)
    prod = shots * pct / 100.0
    return prod.mean(axis=1, skipna=True)


def _minutes_share_of_peak_s1(df):
    slots = _slot_matrix(df, "minutes")
    if slots is None:
        return _nan_series(df)
    minutes_s1 = slots[1]
    observed_max = slots.max(axis=1, skipna=True)
    valid = (observed_max > 0) & minutes_s1.notna()
    denom = observed_max.where(observed_max > 0)
    result = (minutes_s1 / denom).where(valid)
    return result.astype(float)


def _age_distance_from_peak(df):
    if "age_s1" not in df.columns:
        return _nan_series(df)
    age = _to_float_series(df, "age_s1")
    return (age - 27.0).abs()


def _valuation_log_ratio(df):
    if not _has_columns(df, ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1"]):
        return _nan_series(df)
    mv = _to_float_series(df, "mv_start_eur_s1")
    fee = _to_float_series(df, "tm_prior_max_fee_eur_s1")
    a = mv.to_numpy(dtype=float)
    b = fee.to_numpy(dtype=float)
    valid = (a > 0) & (b > 0)
    out = np.full(a.shape, np.nan, dtype=float)
    out[valid] = np.log(a[valid] / b[valid])
    return pd.Series(out, index=df.index, dtype=float)


def _environment_quality_index(df):
    if not _has_columns(df, ["club_tier_s1", "tier_s1"]):
        return _nan_series(df)
    club_tier = _to_float_series(df, "club_tier_s1")
    tier = _to_float_series(df, "tier_s1")
    return 0.5 * ((5.0 - club_tier) / 4.0) + 0.5 * ((8.0 - tier) / 7.0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["box_touch_rate_mean_observed"] = _row_mean_observed(df, "Touches in box per 90")
    out["offensive_duel_win_mean_observed"] = _row_mean_observed(df, "Offensive duels won, %")
    out["progressive_runs_trend_slope"] = _progressive_runs_slope(df, "Progressive runs per 90")
    out["shots_on_target_per90_mean_observed"] = _shots_on_target_per90_mean(df)
    out["minutes_share_of_career_peak_s1"] = _minutes_share_of_peak_s1(df)
    out["age_distance_from_peak"] = _age_distance_from_peak(df)
    out["valuation_to_career_peak_fee_log_ratio"] = _valuation_log_ratio(df)
    out["environment_quality_index_s1"] = _environment_quality_index(df)

    return out[[
        "box_touch_rate_mean_observed",
        "offensive_duel_win_mean_observed",
        "progressive_runs_trend_slope",
        "shots_on_target_per90_mean_observed",
        "minutes_share_of_career_peak_s1",
        "age_distance_from_peak",
        "valuation_to_career_peak_fee_log_ratio",
        "environment_quality_index_s1",
    ]]