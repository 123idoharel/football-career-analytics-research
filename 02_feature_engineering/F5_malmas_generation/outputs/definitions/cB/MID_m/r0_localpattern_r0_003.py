SLOTS = [1, 2, 3, 4, 5]


def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _raw_column(df, name):
    if name in df.columns:
        return df[name]
    return pd.Series(np.nan, index=df.index, dtype="object")


def _pooled_quantile(df, prefix, q):
    vals = [_numeric_column(df, f"{prefix}_s{k}") for k in SLOTS]
    pooled = pd.concat(vals, ignore_index=True).dropna()
    if pooled.empty:
        return np.nan
    return float(pooled.quantile(q))


def _mv_momentum_s1(df):
    start = _numeric_column(df, "mv_start_eur_s1")
    end = _numeric_column(df, "mv_end_eur_s1")
    valid = start.notna() & end.notna() & (start > 0)
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out.loc[valid] = end[valid] / start[valid]
    return out


def _tier_step_count(df):
    tiers = [_raw_column(df, f"tier_s{k}") for k in SLOTS]
    count = pd.Series(0.0, index=df.index)
    comparable = pd.Series(0.0, index=df.index)
    for a, b in zip(tiers[:-1], tiers[1:]):
        valid = a.notna() & b.notna()
        comparable += valid.astype(float)
        count += (valid & (a != b)).astype(float)
    return count.where(comparable > 0, np.nan)


def _prog_pass_peak_gap(df):
    cols = [_numeric_column(df, f"Progressive passes per 90_s{k}") for k in SLOTS]
    s1 = cols[0]
    peak = pd.concat(cols, axis=1).max(axis=1, skipna=True)
    gap = peak - s1
    return gap.where(s1.notna(), np.nan)


def _elite_dribble_season_share(df):
    d_cols = [_numeric_column(df, f"Dribbles per 90_s{k}") for k in SLOTS]
    p_cols = [_numeric_column(df, f"Successful dribbles, %_s{k}") for k in SLOTS]
    q_d = _pooled_quantile(df, "Dribbles per 90", 0.75)
    q_p = _pooled_quantile(df, "Successful dribbles, %", 0.75)

    flags = pd.Series(0.0, index=df.index)
    valid_count = pd.Series(0.0, index=df.index)
    for d, p in zip(d_cols, p_cols):
        valid = d.notna() & p.notna()
        valid_count += valid.astype(float)
        flags += (valid & (d > q_d) & (p > q_p)).astype(float)
    return (flags / valid_count).where(valid_count > 0, np.nan)


def _assist_overperformance_mean(df):
    diffs = []
    for k in SLOTS:
        a = _numeric_column(df, f"Assists per 90_s{k}")
        x = _numeric_column(df, f"xA per 90_s{k}")
        d = a - x
        d = d.where(a.notna() & x.notna(), np.nan)
        diffs.append(d)
    return pd.concat(diffs, axis=1).mean(axis=1, skipna=True)


def _prog_pass_accuracy_volatility(df):
    cols = [_numeric_column(df, f"Accurate progressive passes, %_s{k}") for k in SLOTS]
    return pd.concat(cols, axis=1).std(axis=1, ddof=1, skipna=True)


def _box_pass_high_volume_share(df):
    q = _pooled_quantile(df, "Passes to penalty area per 90", 0.75)
    flags = pd.Series(0.0, index=df.index)
    valid_count = pd.Series(0.0, index=df.index)
    for k in SLOTS:
        v = _numeric_column(df, f"Passes to penalty area per 90_s{k}")
        valid = v.notna()
        valid_count += valid.astype(float)
        flags += (valid & (v > q)).astype(float)
    return (flags / valid_count).where(valid_count > 0, np.nan)


def _minutes_per_match_trend(df):
    minutes = [_numeric_column(df, f"minutes_s{k}").to_numpy() for k in SLOTS]
    matches = [_numeric_column(df, f"matches_s{k}").to_numpy() for k in SLOTS]
    n = len(df)
    result = np.full(n, np.nan, dtype="float64")
    for i in range(n):
        xs, ys = [], []
        for idx, k in enumerate(SLOTS):
            m = minutes[idx][i]
            mt = matches[idx][i]
            if np.isfinite(m) and np.isfinite(mt) and mt > 0:
                xs.append(float(k))
                ys.append(m / mt)
        if len(xs) >= 2:
            result[i] = float(np.polyfit(np.array(xs), np.array(ys), 1)[0])
    return pd.Series(result, index=df.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["mv_momentum_s1"] = _mv_momentum_s1(df)
    out["tier_step_count"] = _tier_step_count(df)
    out["prog_pass_peak_gap"] = _prog_pass_peak_gap(df)
    out["elite_dribble_season_share"] = _elite_dribble_season_share(df)
    out["assist_overperformance_mean"] = _assist_overperformance_mean(df)
    out["prog_pass_accuracy_volatility"] = _prog_pass_accuracy_volatility(df)
    out["box_pass_high_volume_share"] = _box_pass_high_volume_share(df)
    out["minutes_per_match_trend"] = _minutes_per_match_trend(df)
    return out