SLOTS = (1, 2, 3, 4, 5)


def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slots(df, prefix):
    return pd.DataFrame(
        {k: _num(df, f"{prefix}_s{k}") for k in SLOTS},
        index=df.index,
    )


def _market_premium_over_output_log(df):
    mv = _num(df, "mv_start_eur_s1")
    xg = _slots(df, "xG per 90")
    xa = _slots(df, "xA per 90")
    both = xg.notna() & xa.notna()
    output = (xg + xa).where(both)
    output_mean = output.mean(axis=1, skipna=True)
    valid = mv.gt(0) & output_mean.gt(0)
    mv_safe = mv.where(valid)
    om_safe = output_mean.where(valid)
    return np.log(mv_safe) - np.log(om_safe)


def _xg_per90_in_top_tier_seasons(df):
    tier = _slots(df, "tier")
    xg = _slots(df, "xG per 90")
    mask = (tier == 1) & xg.notna()
    return xg.where(mask).mean(axis=1, skipna=True)


def _accurate_box_passes_per90_mean_observed(df):
    p = _slots(df, "Passes to penalty area per 90")
    a = _slots(df, "Accurate passes to penalty area, %")
    both = p.notna() & a.notna()
    prod = (p * a / 100.0).where(both)
    return prod.mean(axis=1, skipna=True)


def _deep_cross_share_s1(df):
    deep = _num(df, "Deep completed crosses per 90_s1")
    crosses = _num(df, "Crosses per 90_s1")
    ok = crosses.gt(0)
    return deep / crosses.where(ok)


def _progressive_carry_share_s1(df):
    runs = _num(df, "Progressive runs per 90_s1")
    passes = _num(df, "Progressive passes per 90_s1")
    total = runs + passes
    ok = total.gt(0)
    return runs / total.where(ok)


def _defensive_duel_success_slope(df):
    y_df = _slots(df, "Defensive duels won, %")
    Y = y_df.to_numpy(dtype=float)
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    x = -np.array(SLOTS, dtype=float)
    Xm = np.broadcast_to(x, Y.shape)
    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)
    xbar = (Xm * M).sum(axis=1) / n_safe
    ybar = Y0.sum(axis=1) / n_safe
    dx = Xm - xbar[:, None]
    dy = Y0 - ybar[:, None]
    Sxy = (dx * dy * M).sum(axis=1)
    Sxx = (dx * dx * M).sum(axis=1)
    ok = (n >= 2) & (Sxx > 0)
    slope = np.where(ok, Sxy / np.where(ok, Sxx, 1.0), np.nan)
    return pd.Series(slope, index=y_df.index, dtype=float)


def _smart_pass_accuracy_mean_observed(df):
    acc = _slots(df, "Accurate smart passes, %")
    return acc.mean(axis=1, skipna=True)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["market_premium_over_output_log"] = _market_premium_over_output_log(df)
    out["xg_per90_in_top_tier_seasons"] = _xg_per90_in_top_tier_seasons(df)
    out["accurate_box_passes_per90_mean_observed"] = _accurate_box_passes_per90_mean_observed(df)
    out["deep_cross_share_s1"] = _deep_cross_share_s1(df)
    out["progressive_carry_share_s1"] = _progressive_carry_share_s1(df)
    out["defensive_duel_success_slope"] = _defensive_duel_success_slope(df)
    out["smart_pass_accuracy_mean_observed"] = _smart_pass_accuracy_mean_observed(df)
    return out