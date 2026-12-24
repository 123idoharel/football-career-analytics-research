def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base_name, n_slots=5):
    cols = {}
    for k in range(1, n_slots + 1):
        cols[k] = _numeric_column(df, f"{base_name}_s{k}")
    return pd.DataFrame(cols, index=df.index)


def _row_mean_observed(slots):
    return slots.mean(axis=1, skipna=True)


def _progressive_runs_slope(slots):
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
    return pd.Series(slope, index=slots.index, dtype=float)


def _shots_on_target_per90_mean(shots_slots, pct_slots):
    prod = shots_slots * pct_slots / 100.0
    return prod.mean(axis=1, skipna=True)


def _minutes_share_of_peak_s1(minutes_slots):
    minutes_s1 = minutes_slots[1]
    observed_max = minutes_slots.max(axis=1, skipna=True)
    valid = (observed_max > 0) & minutes_s1.notna()
    denom = np.where(observed_max > 0, observed_max, np.nan)
    result = np.where(valid, minutes_s1 / denom, np.nan)
    return pd.Series(result, index=minutes_slots.index, dtype=float)


def _age_distance_from_peak(age_s1):
    return (age_s1 - 27.0).abs()


def _valuation_log_ratio(mv, fee):
    a = mv.to_numpy(dtype=float)
    b = fee.to_numpy(dtype=float)
    valid = (a > 0) & (b > 0)
    out = np.full(a.shape, np.nan, dtype=float)
    out[valid] = np.log(a[valid] / b[valid])
    return pd.Series(out, index=mv.index, dtype=float)


def _environment_quality_index(club_tier, tier):
    return 0.5 * ((5.0 - club_tier) / 4.0) + 0.5 * ((8.0 - tier) / 7.0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    box_slots = _slot_frame(df, "Touches in box per 90")
    out["box_touch_rate_mean_observed"] = _row_mean_observed(box_slots)

    duel_slots = _slot_frame(df, "Offensive duels won, %")
    out["offensive_duel_win_mean_observed"] = _row_mean_observed(duel_slots)

    prog_slots = _slot_frame(df, "Progressive runs per 90")
    out["progressive_runs_trend_slope"] = _progressive_runs_slope(prog_slots)

    shots_slots = _slot_frame(df, "Shots per 90")
    sot_pct_slots = _slot_frame(df, "Shots on target, %")
    out["shots_on_target_per90_mean_observed"] = _shots_on_target_per90_mean(
        shots_slots, sot_pct_slots
    )

    minutes_slots = _slot_frame(df, "minutes")
    out["minutes_share_of_career_peak_s1"] = _minutes_share_of_peak_s1(minutes_slots)

    age_s1 = _numeric_column(df, "age_s1")
    out["age_distance_from_peak"] = _age_distance_from_peak(age_s1)

    mv_start = _numeric_column(df, "mv_start_eur_s1")
    fee_max = _numeric_column(df, "tm_prior_max_fee_eur_s1")
    out["valuation_to_career_peak_fee_log_ratio"] = _valuation_log_ratio(mv_start, fee_max)

    club_tier = _numeric_column(df, "club_tier_s1")
    tier = _numeric_column(df, "tier_s1")
    out["environment_quality_index_s1"] = _environment_quality_index(club_tier, tier)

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