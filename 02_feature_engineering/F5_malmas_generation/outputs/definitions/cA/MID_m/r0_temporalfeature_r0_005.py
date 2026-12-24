def _numeric_block(df, cols):
    """Return numeric frame aligned to df.index; missing source columns become NaN."""
    data = {}
    for c in cols:
        if c in df.columns:
            data[c] = pd.to_numeric(df[c], errors="coerce")
        else:
            data[c] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(data, index=df.index)


def _mv_momentum_log_s1_vs_s2(df):
    s1 = _numeric_block(df, ["mv_start_eur_s1"])["mv_start_eur_s1"]
    s2 = _numeric_block(df, ["mv_start_eur_s2"])["mv_start_eur_s2"]
    s1p = s1.where(s1 > 0)
    s2p = s2.where(s2 > 0)
    ratio = s1p / s2p
    return pd.Series(np.log(ratio), index=df.index, dtype="float64")


def _tier_step_s2_to_s1(df):
    # tier_s1 / tier_s2 are referenced by the logic but not listed in base_columns;
    # if absent, the feature is returned as NaN.
    blk = _numeric_block(df, ["tier_s1", "tier_s2"])
    return blk["tier_s2"] - blk["tier_s1"]


def _progressive_passes_trend_slope(df):
    cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    blk = _numeric_block(df, cols)
    Y = blk.values.astype("float64")
    mask = ~np.isnan(Y)
    x = -np.arange(1, 6, dtype="float64")
    Xb = np.broadcast_to(x, Y.shape)

    n = mask.sum(axis=1).astype("float64")
    Y0 = np.where(mask, Y, 0.0)
    Xm = np.where(mask, Xb, 0.0)
    Sx = Xm.sum(axis=1)
    Sy = Y0.sum(axis=1)
    Sxy = (Xm * Y0).sum(axis=1)
    Sxx = (Xm * Xm).sum(axis=1)

    denom = n * Sxx - Sx ** 2
    valid = (n >= 2) & (denom != 0)
    safe_denom = np.where(valid, denom, 1.0)
    slope = np.where(valid, (n * Sxy - Sx * Sy) / safe_denom, np.nan)
    return pd.Series(slope, index=df.index, dtype="float64")


def _final_third_peak_recency(df):
    cols = [f"Passes to final third per 90_s{k}" for k in range(1, 6)]
    blk = _numeric_block(df, cols)
    Y = blk.values.astype("float64")
    any_obs = ~np.all(np.isnan(Y), axis=1)
    filled = np.where(np.isnan(Y), -np.inf, Y)
    # argmax returns the first maximum -> smallest k (most recent) on ties
    k_idx = filled.argmax(axis=1) + 1
    recency = np.where(any_obs, k_idx.astype("float64"), np.nan)
    return pd.Series(recency, index=df.index, dtype="float64")


def _xA_consistency_cv(df):
    cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    blk = _numeric_block(df, cols)
    std = blk.std(axis=1, ddof=1)   # NaN when fewer than 2 observed slots
    mean = blk.mean(axis=1)
    cv = std / mean.where(mean != 0)
    return pd.Series(cv, index=df.index, dtype="float64")


def _minutes_per_match_share_s1(df):
    blk = _numeric_block(df, ["minutes_s1", "matches_s1"])
    matches = blk["matches_s1"].where(blk["matches_s1"] > 0)
    share = blk["minutes_s1"] / (90.0 * matches)
    return pd.Series(share, index=df.index, dtype="float64")


def _injury_days_per_observed_season(df):
    cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    blk = _numeric_block(df, cols)
    total = blk.sum(axis=1, skipna=True)
    cnt = blk.notna().sum(axis=1).astype("float64")
    denom = (365.0 * cnt).where(cnt > 0)
    result = total / denom
    return pd.Series(result, index=df.index, dtype="float64")


def _defensive_duel_stability_std(df):
    cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    blk = _numeric_block(df, cols)
    std = blk.std(axis=1, ddof=1)   # NaN when fewer than 2 observed slots
    return pd.Series(std, index=df.index, dtype="float64")


def engineer_features(df):
    out = pd.DataFrame(index=df.index)
    out["mv_momentum_log_s1_vs_s2"] = _mv_momentum_log_s1_vs_s2(df)
    out["tier_step_s2_to_s1"] = _tier_step_s2_to_s1(df)
    out["progressive_passes_trend_slope"] = _progressive_passes_trend_slope(df)
    out["final_third_peak_recency"] = _final_third_peak_recency(df)
    out["xA_consistency_cv"] = _xA_consistency_cv(df)
    out["minutes_per_match_share_s1"] = _minutes_per_match_share_s1(df)
    out["injury_days_per_observed_season"] = _injury_days_per_observed_season(df)
    out["defensive_duel_stability_std"] = _defensive_duel_stability_std(df)
    return out