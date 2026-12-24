def _slot_series(df, base, k):
    col = f"{base}_s{k}"
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _base_present(df, base):
    if base in df.columns:
        return True
    prefix = f"{base}_s"
    return any(str(c).startswith(prefix) for c in df.columns)


def _check_bases(df, bases):
    return all(_base_present(df, b) for b in bases)


def _paired(df, a, b):
    pairs = []
    for k in range(1, 6):
        sa = _slot_series(df, a, k)
        sb = _slot_series(df, b, k)
        if sa is None or sb is None:
            continue
        mask = sa.notna() & sb.notna()
        pairs.append((sa, sb, mask))
    return pairs


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _workload_weighted_save_rate(df):
    if not _check_bases(df, ["Save rate, %", "Shots against per 90"]):
        return _nan_series(df)
    pairs = _paired(df, "Save rate, %", "Shots against per 90")
    if not pairs:
        return _nan_series(df)
    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    cnt = pd.Series(0, index=df.index)
    for sa, sb, m in pairs:
        num = num + (sa * sb).where(m, 0.0)
        den = den + sb.where(m, 0.0)
        cnt = cnt + m.astype(int)
    return (num / den.where(den > 0)).where((cnt > 0) & (den > 0))


def _conceded_minus_xg(df):
    if not _check_bases(df, ["Conceded goals per 90", "xG against per 90"]):
        return _nan_series(df)
    pairs = _paired(df, "Conceded goals per 90", "xG against per 90")
    if not pairs:
        return _nan_series(df)
    total = pd.Series(0.0, index=df.index)
    cnt = pd.Series(0, index=df.index)
    for sa, sb, m in pairs:
        total = total + (sa - sb).where(m, 0.0)
        cnt = cnt + m.astype(int)
    return (total / cnt.where(cnt > 0)).where(cnt > 0)


def _pooled_ratio(df, num_base, den_base):
    if not _check_bases(df, [num_base, den_base]):
        return _nan_series(df)
    pairs = _paired(df, num_base, den_base)
    if not pairs:
        return _nan_series(df)
    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    cnt = pd.Series(0, index=df.index)
    for sa, sb, m in pairs:
        num = num + sa.where(m, 0.0)
        den = den + sb.where(m, 0.0)
        cnt = cnt + m.astype(int)
    return (num / den.where(den > 0)).where((cnt > 0) & (den > 0))


def _completed_passes_per_90(df):
    if not _check_bases(df, ["Accurate passes, %", "Passes per 90"]):
        return _nan_series(df)
    pairs = _paired(df, "Accurate passes, %", "Passes per 90")
    if not pairs:
        return _nan_series(df)
    total = pd.Series(0.0, index=df.index)
    cnt = pd.Series(0, index=df.index)
    for sa, sb, m in pairs:
        total = total + (sb * sa / 100.0).where(m, 0.0)
        cnt = cnt + m.astype(int)
    return (total / cnt.where(cnt > 0)).where(cnt > 0)


def _minutes_per_match_cv(df):
    if not _check_bases(df, ["minutes", "matches"]):
        return _nan_series(df)
    cols = []
    for k in range(1, 6):
        mi = _slot_series(df, "minutes", k)
        ma = _slot_series(df, "matches", k)
        if mi is None or ma is None:
            continue
        valid = mi.notna() & ma.notna() & (ma > 0)
        cols.append((mi / ma.where(ma > 0)).where(valid))
    if not cols:
        return _nan_series(df)
    M = pd.concat(cols, axis=1)
    mean = M.mean(axis=1, skipna=True)
    sd = M.std(axis=1, ddof=1, skipna=True)
    count = M.count(axis=1)
    return (sd / mean.where(mean > 0)).where((count >= 2) & (mean > 0))


def _long_pass_accuracy_slope(df):
    base = "Accurate long passes, %"
    if not _base_present(df, base):
        return _nan_series(df)
    n = pd.Series(0.0, index=df.index)
    St = pd.Series(0.0, index=df.index)
    Sy = pd.Series(0.0, index=df.index)
    Stt = pd.Series(0.0, index=df.index)
    Sty = pd.Series(0.0, index=df.index)
    any_slot = False
    for k in range(1, 6):
        y = _slot_series(df, base, k)
        if y is None:
            continue
        any_slot = True
        t = float(6 - k)
        m = y.notna()
        yv = y.where(m, 0.0)
        n = n + m.astype(float)
        St = St + m.astype(float) * t
        Sy = Sy + yv
        Stt = Stt + m.astype(float) * (t * t)
        Sty = Sty + yv * t
    if not any_slot:
        return _nan_series(df)
    denom = n * Stt - St * St
    slope = (n * Sty - St * Sy) / denom.where(denom != 0)
    return slope.where((n >= 2) & (denom != 0))


def _competitive_tier_mean(df):
    if not _base_present(df, "tier"):
        return _nan_series(df)
    cols = []
    for k in range(1, 6):
        s = _slot_series(df, "tier", k)
        if s is not None:
            cols.append(s)
    if not cols:
        return _nan_series(df)
    M = pd.concat(cols, axis=1)
    return M.mean(axis=1, skipna=True)


def _observed_seasons_count(df):
    if not _base_present(df, "Save rate, %"):
        return pd.Series(0, index=df.index, dtype="int64")
    cnt = pd.Series(0, index=df.index, dtype="int64")
    for k in range(1, 6):
        s = _slot_series(df, "Save rate, %", k)
        if s is not None:
            cnt = cnt + s.notna().astype("int64")
    return cnt


def compute_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)
    out["save_rate_workload_weighted_obs"] = _workload_weighted_save_rate(df)
    out["conceded_minus_xg_against_obs"] = _conceded_minus_xg(df)
    out["exits_per_conceded_goal_obs"] = _pooled_ratio(df, "Exits per 90", "Conceded goals per 90")
    out["long_pass_share_of_passes_obs"] = _pooled_ratio(df, "Long passes per 90", "Passes per 90")
    out["completed_passes_per_90_obs"] = _completed_passes_per_90(df)
    out["minutes_per_match_cv_obs"] = _minutes_per_match_cv(df)
    out["long_pass_accuracy_slope_obs"] = _long_pass_accuracy_slope(df)
    out["competitive_tier_mean_obs"] = _competitive_tier_mean(df)
    out["observed_seasons_count"] = _observed_seasons_count(df)
    return out