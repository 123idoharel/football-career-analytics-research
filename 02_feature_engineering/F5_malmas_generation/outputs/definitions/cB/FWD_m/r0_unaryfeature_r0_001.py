def _slot_frame(df, base, slots=(1, 2, 3, 4, 5)):
    data = {}
    for k in slots:
        name = f"{base}_s{k}"
        if name in df.columns:
            data[k] = pd.to_numeric(df[name], errors="coerce")
        else:
            data[k] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(data, index=df.index, dtype="float64")


def _single_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slope_recency(matrix):
    ks = np.array(list(matrix.columns), dtype=float)
    x = -ks
    vals = matrix.to_numpy(dtype=float)
    mask = (~np.isnan(vals)).astype(float)
    y = np.nan_to_num(vals, nan=0.0)

    n = mask.sum(axis=1)
    sx = (mask * x).sum(axis=1)
    sy = (mask * y).sum(axis=1)
    sxy = (mask * x * y).sum(axis=1)
    sxx = (mask * x * x).sum(axis=1)

    num = n * sxy - sx * sy
    den = n * sxx - sx * sx
    valid = (n >= 2) & (den != 0)
    den_safe = np.where(valid, den, np.nan)
    slope = num / den_safe
    return pd.Series(slope, index=matrix.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # xG per 90 features
    xg = _slot_frame(df, "xG per 90")
    out["xg90_mean_observed"] = xg.mean(axis=1, skipna=True)
    out["xg90_trend_slope"] = _slope_recency(xg)

    # Goal conversion volatility
    gc = _slot_frame(df, "Goal conversion, %")
    out["goal_conversion_volatility"] = gc.std(axis=1, skipna=True, ddof=1)

    # Dribble success mean
    dr = _slot_frame(df, "Successful dribbles, %")
    out["dribble_success_mean_observed"] = dr.mean(axis=1, skipna=True)

    # Age distance from peak
    age_s1 = _single_col(df, "age_s1")
    out["age_distance_from_peak"] = (age_s1 - 27).abs()

    # Tier step between s1 and s2 (lower tier = stronger league)
    tier_s1 = _single_col(df, "tier_s1")
    tier_s2 = _single_col(df, "tier_s2")
    out["tier_step_s1_vs_s2"] = tier_s1 - tier_s2

    # Log10 market value at season end
    mv = _single_col(df, "mv_end_eur_s1")
    out["log10_market_value_end_s1"] = np.log10(mv.where(mv > 0))

    # Minutes share of peak workload
    mins = _slot_frame(df, "minutes")
    peak = mins.max(axis=1, skipna=True)
    peak = peak.where(peak > 0)
    minutes_s1 = _single_col(df, "minutes_s1")
    out["minutes_share_of_peak_workload"] = minutes_s1 / peak

    # Log1p of mean injury days over observed slots
    inj = _slot_frame(df, "inj_days_out")
    inj_mean = inj.mean(axis=1, skipna=True)
    out["log1p_injury_days_mean_observed"] = np.log1p(inj_mean.where(inj_mean > -1))

    return out