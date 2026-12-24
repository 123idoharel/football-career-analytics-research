def _cols_present(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _mv_drawdown_from_peak_log(df):
    name = "mv_drawdown_from_peak_log"
    cols = [f"mv_season_end_eur_s{k}" for k in range(1, 6)]
    if not _cols_present(df, cols):
        return _nan_series(df, name)
    vals = pd.DataFrame({c: _numeric(df, c) for c in cols}, index=df.index)
    vals = vals.where(vals > 0)
    logs = np.log(vals)
    peak = logs.max(axis=1, skipna=True)
    s1 = logs[cols[0]]
    out = s1 - peak
    out = out.where(s1.notna() & peak.notna())
    return out.rename(name)


def _mv_log_volatility_observed(df):
    name = "mv_log_volatility_observed"
    cols = [f"mv_season_end_eur_s{k}" for k in range(1, 6)]
    if not _cols_present(df, cols):
        return _nan_series(df, name)
    vals = pd.DataFrame({c: _numeric(df, c) for c in cols}, index=df.index)
    vals = vals.where(vals > 0)
    logs = np.log(vals)
    count = logs.count(axis=1)
    std = logs.std(axis=1, ddof=1)
    mean_abs = logs.mean(axis=1).abs()
    denom = mean_abs.where(mean_abs > 0)
    out = std / denom
    out = out.where(count >= 2)
    return out.rename(name)


def _attacking_output_drawdown_from_peak(df):
    name = "attacking_output_drawdown_from_peak"
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    xa_cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    cols = xg_cols + xa_cols
    if not _cols_present(df, cols):
        return _nan_series(df, name)
    o_list = {}
    for k in range(1, 6):
        xg = _numeric(df, f"xG per 90_s{k}")
        xa = _numeric(df, f"xA per 90_s{k}")
        both = xg.notna() & xa.notna()
        o_list[k] = (xg + xa).where(both)
    o = pd.DataFrame(o_list, index=df.index)
    peak = o.max(axis=1, skipna=True)
    o1 = o[1]
    out = o1 - peak
    out = out.where(o1.notna() & peak.notna())
    return out.rename(name)


def _recent_injury_days_vs_history_ratio(df):
    name = "recent_injury_days_vs_history_ratio"
    cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if not _cols_present(df, cols):
        return _nan_series(df, name)
    s1 = _numeric(df, "inj_days_out_s1")
    hist = pd.DataFrame(
        {f"inj_days_out_s{k}": _numeric(df, f"inj_days_out_s{k}") for k in range(2, 6)},
        index=df.index,
    )
    H = hist.mean(axis=1, skipna=True)
    den = H + 1
    den = den.where(den > 0)
    num = s1 + 1
    out = num / den
    out = out.where(s1.notna() & H.notna() & den.notna())
    return out.rename(name)


def _minutes_tier_weighted_s1(df):
    name = "minutes_tier_weighted_s1"
    cols = ["minutes_s1", "tier_s1"]
    if not _cols_present(df, cols):
        return _nan_series(df, name)
    minutes = _numeric(df, "minutes_s1")
    tier = _numeric(df, "tier_s1")
    valid_tier = tier.where(tier.between(1, 8))
    out = minutes * (9 - valid_tier)
    out = out.where(minutes.notna() & valid_tier.notna())
    return out.rename(name)


def build_derived_features(df):
    features = [
        _mv_drawdown_from_peak_log(df),
        _mv_log_volatility_observed(df),
        _attacking_output_drawdown_from_peak(df),
        _recent_injury_days_vs_history_ratio(df),
        _minutes_tier_weighted_s1(df),
    ]
    out = pd.concat(features, axis=1)
    out.index = df.index
    return out