def _numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, base, slots=(1, 2, 3, 4, 5)):
    return pd.DataFrame(
        {k: _numeric(df, f"{base}_s{k}") for k in slots},
        index=df.index,
    )


def _finishing_overperformance(df):
    goals = _slot_matrix(df, "Goals per 90")
    xg = _slot_matrix(df, "xG per 90")
    diff = goals - xg
    return diff.mean(axis=1, skipna=True)


def _log_market_value_momentum(df):
    s1 = _numeric(df, "mv_season_end_eur_s1")
    s2 = _numeric(df, "mv_season_end_eur_s2")
    valid = (s1 > 0) & (s2 > 0)
    ratio = s1.where(valid) / s2.where(valid)
    return pd.Series(np.log(ratio.where(valid)), index=df.index, dtype=float)


def _pooled_xg_per_shot(df):
    xg = _slot_matrix(df, "xG per 90")
    sh = _slot_matrix(df, "Shots per 90")
    both = xg.notna() & sh.notna()
    xg_sum = xg.where(both).sum(axis=1, min_count=1)
    sh_sum = sh.where(both).sum(axis=1, min_count=1)
    sh_sum = sh_sum.where(sh_sum != 0)
    return xg_sum / sh_sum


def _xa_trend_slope(df):
    xa = _slot_matrix(df, "xA per 90")
    vals = xa.to_numpy(dtype=float)
    m = ~np.isnan(vals)
    v0 = np.where(m, vals, 0.0)
    tvec = np.array([4.0, 3.0, 2.0, 1.0, 0.0])  # s1..s5

    n = m.sum(axis=1).astype(float)
    sx = (m * tvec).sum(axis=1)
    sy = v0.sum(axis=1)
    sxy = (v0 * tvec).sum(axis=1)
    sxx = (m * tvec ** 2).sum(axis=1)

    denom = n * sxx - sx ** 2
    numer = n * sxy - sx * sy

    slope = np.full(len(df), np.nan, dtype=float)
    ok = (n >= 2) & (denom != 0)
    slope[ok] = numer[ok] / denom[ok]
    return pd.Series(slope, index=df.index, dtype=float)


def _minutes_volatility_cv(df):
    mins = _slot_matrix(df, "minutes")
    n = mins.notna().sum(axis=1)
    mean = mins.mean(axis=1, skipna=True)
    std = mins.std(axis=1, ddof=0, skipna=True)
    mean_safe = mean.where(mean != 0)
    cv = std / mean_safe
    return cv.where(n >= 2)


def _injury_days_mean(df):
    inj = _slot_matrix(df, "inj_days_out")
    return inj.mean(axis=1, skipna=True)


def _league_tier_move(df):
    t1 = _numeric(df, "tier_s1")
    t2 = _numeric(df, "tier_s2")
    return t1 - t2


def derive_forward_features(df):
    out = pd.DataFrame(index=df.index)
    out["finishing_overperformance_mean_observed"] = _finishing_overperformance(df)
    out["log_market_value_momentum_s1_vs_s2"] = _log_market_value_momentum(df)
    out["pooled_xg_per_shot_observed"] = _pooled_xg_per_shot(df)
    out["xa_trend_slope_observed"] = _xa_trend_slope(df)
    out["minutes_volatility_cv_observed"] = _minutes_volatility_cv(df)
    out["injury_days_mean_observed"] = _injury_days_mean(df)
    out["league_tier_move_s2_to_s1"] = _league_tier_move(df)
    return out