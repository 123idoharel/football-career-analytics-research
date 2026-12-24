def _get_slot_columns(df, base):
    prefix = base + "_s"
    slots = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                slots[int(suffix)] = c
    return slots


def _slot_matrix(df, base):
    slots = _get_slot_columns(df, base)
    ks = sorted(slots)
    n = len(df)
    if not ks:
        return np.empty(0, dtype=float), np.empty((n, 0), dtype=float)
    vals = np.column_stack(
        [pd.to_numeric(df[slots[k]], errors="coerce").to_numpy(dtype=float) for k in ks]
    )
    return np.array(ks, dtype=float), vals


def _s1_vector(df, base):
    col = base + "_s1"
    n = len(df)
    if col not in df.columns:
        return np.full(n, np.nan)
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _row_slope(ks, vals):
    n = vals.shape[0]
    if ks.size == 0:
        return np.full(n, np.nan)
    x = -ks
    mask = ~np.isnan(vals)
    xm = np.where(mask, x[None, :], 0.0)
    ym = np.where(mask, vals, 0.0)
    cnt = mask.sum(axis=1).astype(float)
    Sx = xm.sum(axis=1)
    Sy = ym.sum(axis=1)
    Sxy = (xm * ym).sum(axis=1)
    Sxx = (xm * xm).sum(axis=1)
    num = cnt * Sxy - Sx * Sy
    den = cnt * Sxx - Sx ** 2
    out = np.full(n, np.nan)
    ok = (cnt >= 2) & (den > 0)
    np.divide(num, den, out=out, where=ok)
    return out


def _row_mean_and_count(ks, vals):
    n = vals.shape[0]
    if ks.size == 0:
        return np.full(n, np.nan), np.zeros(n)
    mask = ~np.isnan(vals)
    cnt = mask.sum(axis=1).astype(float)
    total = np.where(mask, vals, 0.0).sum(axis=1)
    mean = np.full(n, np.nan)
    np.divide(total, cnt, out=mean, where=cnt > 0)
    return mean, cnt


def _feature_smart_pass_rate(df):
    ks, vals = _slot_matrix(df, "Smart passes per 90")
    s1 = _s1_vector(df, "Smart passes per 90")
    mean_s, _ = _row_mean_and_count(ks, vals)
    out = np.full(len(df), np.nan)
    ok = (~np.isnan(s1)) & (~np.isnan(mean_s)) & (mean_s > 0)
    np.divide(s1, mean_s, out=out, where=ok)
    return out


def _feature_xa_slope(df):
    ks, vals = _slot_matrix(df, "xA per 90")
    return _row_slope(ks, vals)


def _feature_penalty_accuracy_slope(df):
    ks, vals = _slot_matrix(df, "Accurate passes to penalty area, %")
    return _row_slope(ks, vals)


def _feature_interceptions_slope(df):
    ks, vals = _slot_matrix(df, "Interceptions per 90")
    return _row_slope(ks, vals)


def _feature_duel_cv(df):
    ks, vals = _slot_matrix(df, "Duels won, %")
    n = len(df)
    if ks.size == 0:
        return np.full(n, np.nan)
    mask = ~np.isnan(vals)
    mean, cnt = _row_mean_and_count(ks, vals)
    dev = np.where(mask, vals - mean[:, None], 0.0)
    ss = (dev ** 2).sum(axis=1)
    out = np.full(n, np.nan)
    ok_var = cnt >= 2
    var = np.full(n, np.nan)
    np.divide(ss, cnt - 1, out=var, where=ok_var)
    std = np.full(n, np.nan)
    np.sqrt(var, out=std, where=ok_var & (var >= 0))
    ok = ok_var & (~np.isnan(mean)) & (mean > 0)
    np.divide(std, mean, out=out, where=ok)
    return out


def _feature_mean_full_match_eq(df):
    ks, vals = _slot_matrix(df, "minutes")
    mean, _ = _row_mean_and_count(ks, vals)
    return mean / 90.0


def _feature_injury_fraction_s1(df):
    v = _s1_vector(df, "inj_days_out")
    return v / 365.0


def _feature_log10_mv_s1(df):
    v = _s1_vector(df, "mv_start_eur")
    out = np.full(len(df), np.nan)
    ok = (~np.isnan(v)) & (v > 0)
    safe = np.where(ok, v, 1.0)
    np.log10(safe, out=out, where=ok)
    return out


def _feature_age_distance_peak(df):
    v = _s1_vector(df, "age")
    return np.abs(v - 26.0)


def _feature_log1p_prior_fee_s1(df):
    v = _s1_vector(df, "tm_prior_max_fee_eur")
    out = np.full(len(df), np.nan)
    ok = (~np.isnan(v)) & (v >= 0)
    safe = np.where(ok, v, 0.0)
    np.log1p(safe, out=out, where=ok)
    return out


def derive_features(df):
    n = len(df)
    result = {}

    specs = [
        ("smart_pass_rate_vs_own_history", "Smart passes per 90", _feature_smart_pass_rate),
        ("xa_trend_slope", "xA per 90", _feature_xa_slope),
        ("penalty_area_pass_accuracy_trend", "Accurate passes to penalty area, %", _feature_penalty_accuracy_slope),
        ("interceptions_trend_slope", "Interceptions per 90", _feature_interceptions_slope),
        ("duel_win_rate_consistency", "Duels won, %", _feature_duel_cv),
        ("mean_full_match_equivalents", "minutes", _feature_mean_full_match_eq),
        ("injury_season_fraction_s1", "inj_days_out", _feature_injury_fraction_s1),
        ("log10_market_value_start_s1", "mv_start_eur", _feature_log10_mv_s1),
        ("age_distance_from_peak_s1", "age", _feature_age_distance_peak),
        ("log1p_prior_max_fee_s1", "tm_prior_max_fee_eur", _feature_log1p_prior_fee_s1),
    ]

    for name, base, func in specs:
        has_base = (len(_get_slot_columns(df, base)) > 0) or ((base + "_s1") in df.columns)
        if has_base:
            values = func(df)
        else:
            values = np.full(n, np.nan)
        result[name] = np.asarray(values, dtype=float)

    return pd.DataFrame(result, index=df.index)