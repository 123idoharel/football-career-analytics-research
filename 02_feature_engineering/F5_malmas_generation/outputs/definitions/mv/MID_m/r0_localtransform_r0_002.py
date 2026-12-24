def _get_numeric(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, prefix, n_slots=5):
    cols = {}
    for k in range(1, n_slots + 1):
        cols[k] = _get_numeric(df, f"{prefix}_s{k}")
    return pd.DataFrame(cols, index=df.index)


def _output_value_efficiency_s1(df):
    xg = _get_numeric(df, "xG per 90_s1")
    xa = _get_numeric(df, "xA per 90_s1")
    mv = _get_numeric(df, "mv_season_end_eur_s1")
    numerator = xg + xa
    denom = mv.where(mv > 0) / 1e6
    return numerator / denom


def _valuation_momentum_log(df):
    mv1 = _get_numeric(df, "mv_season_end_eur_s1").where(lambda s: s > 0)
    mv2 = _get_numeric(df, "mv_season_end_eur_s2").where(lambda s: s > 0)
    return np.log(mv1) - np.log(mv2)


def _expected_output_trend_slope(df):
    xg = _slot_frame(df, "xG per 90")
    xa = _slot_frame(df, "xA per 90")
    valid = (xg.notna() & xa.notna()).values.astype(float)
    y_vals = np.nan_to_num((xg + xa).values.astype(float))
    x_vals = np.array([-k for k in range(1, 6)], dtype=float)

    n = valid.sum(axis=1)
    sx = (valid * x_vals).sum(axis=1)
    sy = (valid * y_vals).sum(axis=1)
    sxx = (valid * x_vals ** 2).sum(axis=1)
    sxy = (valid * x_vals * y_vals).sum(axis=1)

    num = n * sxy - sx * sy
    den = n * sxx - sx ** 2

    slope = np.full(len(df), np.nan, dtype=float)
    ok = (n >= 2) & (den > 0)
    slope[ok] = num[ok] / den[ok]
    return pd.Series(slope, index=df.index)


def _league_step_change_s1_s2(df):
    t1 = _get_numeric(df, "tier_s1")
    t2 = _get_numeric(df, "tier_s2")
    return t2 - t1


def _mean_injury_season_share(df):
    inj = _slot_frame(df, "inj_days_out", 5)
    return inj.mean(axis=1, skipna=True) / 365.0


def _workload_variability_cv(df):
    mins = _slot_frame(df, "minutes", 5)
    count = mins.notna().sum(axis=1)
    mean = mins.mean(axis=1, skipna=True)
    std = mins.std(axis=1, ddof=1, skipna=True)
    ok = (count >= 2) & (mean != 0) & mean.notna()
    result = pd.Series(np.nan, index=df.index, dtype=float)
    result[ok] = std[ok] / mean[ok]
    return result


def _pass_accuracy_volatility(df):
    acc = _slot_frame(df, "Accurate passes, %", 5)
    return acc.std(axis=1, ddof=1, skipna=True)


def _successful_progressive_passes_per90_s1(df):
    prog = _get_numeric(df, "Progressive passes per 90_s1")
    acc = _get_numeric(df, "Accurate progressive passes, %_s1")
    return prog * acc / 100.0


def _mean_defensive_actions_observed(df):
    da = _slot_frame(df, "Successful defensive actions per 90", 5)
    return da.mean(axis=1, skipna=True)


def _finishing_overperformance_s1(df):
    goals = _get_numeric(df, "Goals per 90_s1")
    xg = _get_numeric(df, "xG per 90_s1")
    return goals - xg


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["output_value_efficiency_s1"] = _output_value_efficiency_s1(df)
    out["valuation_momentum_log"] = _valuation_momentum_log(df)
    out["expected_output_trend_slope"] = _expected_output_trend_slope(df)
    out["league_step_change_s1_s2"] = _league_step_change_s1_s2(df)
    out["mean_injury_season_share"] = _mean_injury_season_share(df)
    out["workload_variability_cv"] = _workload_variability_cv(df)
    out["pass_accuracy_volatility"] = _pass_accuracy_volatility(df)
    out["successful_progressive_passes_per90_s1"] = _successful_progressive_passes_per90_s1(df)
    out["mean_defensive_actions_observed"] = _mean_defensive_actions_observed(df)
    out["finishing_overperformance_s1"] = _finishing_overperformance_s1(df)
    return out