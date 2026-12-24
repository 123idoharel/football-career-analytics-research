def _get_series(df, candidates):
    for name in candidates:
        if name in df.columns:
            return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, candidate_templates, slots=(1, 2, 3, 4, 5)):
    data = {}
    for k in slots:
        candidates = [t.format(k=k) for t in candidate_templates]
        data[k] = _get_series(df, candidates).values
    return pd.DataFrame(data, index=df.index, dtype=float)


def compute_progressive_passes_slope(df):
    vals = _slot_frame(df, ["Progressive passes per 90_s{k}"]).values
    mask = ~np.isnan(vals)
    mf = mask.astype(float)
    y0 = np.where(mask, vals, 0.0)
    x = -np.arange(1, 6, dtype=float)

    n = mf.sum(axis=1)
    sx = (mf * x).sum(axis=1)
    sy = y0.sum(axis=1)
    sxy = (y0 * x).sum(axis=1)
    sxx = (mf * x * x).sum(axis=1)

    den = n * sxx - sx ** 2
    valid = (n >= 2) & (den != 0)
    den_safe = np.where(valid, den, 1.0)
    slope = (n * sxy - sx * sy) / den_safe
    slope = np.where(valid, slope, np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def compute_xA_level_adjusted(df):
    xa = _get_series(df, ["xA per 90_s1"])
    tier = _get_series(df, ["tier_s1"])
    result = pd.Series(np.nan, index=df.index, dtype=float)
    if xa.notna().sum() == 0 or tier.notna().sum() == 0:
        return result
    group_median = xa.groupby(tier).transform("median")
    valid = xa.notna() & tier.notna()
    result = (xa - group_median).where(valid)
    return result.astype(float)


def compute_successful_dribbles_mean(df):
    dribbles = _slot_frame(df, ["Dribbles per 90_s{k}"])
    success = _slot_frame(df, ["Successful dribbles, %_s{k}", "Successful dribbles, % _s{k}"])
    product = dribbles * success / 100.0
    return product.mean(axis=1, skipna=True).astype(float)


def compute_final_third_completions_s1(df):
    passes = _get_series(df, ["Passes to final third per 90_s1"])
    accuracy = _get_series(
        df,
        ["Accurate passes to final third, % _s1", "Accurate passes to final third, %_s1"],
    )
    return (passes * accuracy / 100.0).astype(float)


def compute_tier_move_delta(df):
    tier_s1 = _get_series(df, ["tier_s1"])
    tier_d = _get_series(df, ["tier_d"])
    return (tier_d - tier_s1).astype(float)


def compute_market_value_rerating(df):
    pre = _get_series(df, ["mv_pre_transfer_eur"])
    start = _get_series(df, ["mv_season_start_eur_s1"])
    pre_pos = pre.where(pre > 0)
    start_pos = start.where(start > 0)
    return (np.log(pre_pos) - np.log(start_pos)).astype(float)


def compute_accurate_passes_consistency(df):
    vals = _slot_frame(df, ["Accurate passes, %_s{k}"])
    return vals.std(axis=1, ddof=1, skipna=True).astype(float)


def compute_injury_days_mean(df):
    vals = _slot_frame(df, ["inj_days_out_s{k}"])
    return vals.mean(axis=1, skipna=True).astype(float)


def compute_minutes_per_appearance_mean(df):
    minutes = _slot_frame(df, ["minutes_s{k}"])
    matches = _slot_frame(df, ["matches_s{k}"])
    matches_pos = matches.where(matches > 0)
    mpa = minutes / matches_pos
    return mpa.mean(axis=1, skipna=True).astype(float)


def compute_key_passes_recent_vs_history(df):
    kp = _slot_frame(df, ["Key passes per 90_s{k}"])
    s1 = kp[1]
    hist_mean = kp.mean(axis=1, skipna=True)
    return (s1 - hist_mean).where(s1.notna()).astype(float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["progressive_passes_per90_slope"] = compute_progressive_passes_slope(df)
    out["xA_per90_level_adjusted_s1"] = compute_xA_level_adjusted(df)
    out["successful_dribbles_per90_mean"] = compute_successful_dribbles_mean(df)
    out["final_third_completions_per90_s1"] = compute_final_third_completions_s1(df)
    out["tier_move_delta"] = compute_tier_move_delta(df)
    out["market_value_log_rerating"] = compute_market_value_rerating(df)
    out["accurate_passes_consistency"] = compute_accurate_passes_consistency(df)
    out["injury_days_out_mean_observed"] = compute_injury_days_mean(df)
    out["minutes_per_appearance_mean_observed"] = compute_minutes_per_appearance_mean(df)
    out["key_passes_per90_mean_recent_vs_history"] = compute_key_passes_recent_vs_history(df)
    return out


def f(df):
    return derive_features(df)