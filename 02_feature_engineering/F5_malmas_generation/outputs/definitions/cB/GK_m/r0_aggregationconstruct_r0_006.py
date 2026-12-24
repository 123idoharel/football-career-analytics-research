_SLOTS = 5


def _slot_cols(prefix):
    return [f"{prefix}_s{k}" for k in range(1, _SLOTS + 1)]


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _matrix(df, prefix):
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in _slot_cols(prefix)]
    )


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _to_series(values, df, name):
    return pd.Series(values, index=df.index, name=name, dtype=float)


def _save_rate_slope_obs(df):
    name = "save_rate_slope_obs"
    prefix = "Save rate, %"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    M = _matrix(df, prefix)
    t_all = -np.arange(1, _SLOTS + 1, dtype=float)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        m = ~np.isnan(M[i])
        if m.sum() < 2:
            continue
        x = t_all[m]
        y = M[i, m]
        if np.var(x) == 0:
            continue
        out[i] = np.polyfit(x, y, 1)[0]
    return _to_series(out, df, name)


def _prevented_goals_mean_obs(df):
    name = "prevented_goals_mean_obs"
    prefix = "Prevented goals per 90"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    M = _matrix(df, prefix)
    res = pd.DataFrame(M, index=df.index).mean(axis=1, skipna=True)
    res.name = name
    return res.astype(float)


def _prevented_per_xg_faced_obs(df):
    name = "prevented_per_xg_faced_obs"
    p_prefix = "Prevented goals per 90"
    x_prefix = "xG against per 90"
    if not (_has_cols(df, _slot_cols(p_prefix)) and _has_cols(df, _slot_cols(x_prefix))):
        return _nan_series(df, name)
    P = _matrix(df, p_prefix)
    X = _matrix(df, x_prefix)
    paired = ~np.isnan(P) & ~np.isnan(X)
    num = np.where(paired, P, 0.0).sum(axis=1)
    den = np.where(paired, X, 0.0).sum(axis=1)
    any_pair = paired.any(axis=1)
    safe_den = np.where((den == 0) | ~any_pair, np.nan, den)
    out = num / safe_den
    return _to_series(out, df, name)


def _save_rate_consistency_obs(df):
    name = "save_rate_consistency_obs"
    prefix = "Save rate, %"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    sub = pd.DataFrame(_matrix(df, prefix), index=df.index)
    std = sub.std(axis=1, ddof=1, skipna=True)
    std = std.where(sub.count(axis=1) >= 2)
    std.name = name
    return std.astype(float)


def _tier_movement_obs(df):
    name = "tier_movement_obs"
    prefix = "tier"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    M = _matrix(df, prefix)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        obs_idx = np.flatnonzero(~np.isnan(M[i]))
        if obs_idx.size < 2:
            continue
        recent = obs_idx[0]
        oldest = obs_idx[-1]
        out[i] = M[i, recent] - M[i, oldest]
    return _to_series(out, df, name)


def _market_value_log_growth_obs(df):
    name = "market_value_log_growth_obs"
    prefix = "mv_start_eur"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    M = _matrix(df, prefix)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        obs_idx = np.flatnonzero(~np.isnan(M[i]))
        if obs_idx.size < 2:
            continue
        v_recent = M[i, obs_idx[0]]
        v_oldest = M[i, obs_idx[-1]]
        if v_recent > 0 and v_oldest > 0:
            out[i] = math.log(v_recent) - math.log(v_oldest)
    return _to_series(out, df, name)


def _passes_per90_cv_obs(df):
    name = "passes_per90_cv_obs"
    prefix = "Passes per 90"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    sub = pd.DataFrame(_matrix(df, prefix), index=df.index)
    cnt = sub.count(axis=1)
    mean = sub.mean(axis=1, skipna=True)
    std = sub.std(axis=1, ddof=1, skipna=True)
    cv = std / mean
    cv = cv.where((cnt >= 2) & (mean != 0))
    cv.name = name
    return cv.astype(float)


def _paid_transfer_share_s1(df):
    name = "paid_transfer_share_s1"
    cols = ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]
    if not _has_cols(df, cols):
        return _nan_series(df, name)
    num = pd.to_numeric(df[cols[0]], errors="coerce").astype(float)
    den = pd.to_numeric(df[cols[1]], errors="coerce").astype(float)
    out = num / den.where(den != 0)
    out.name = name
    return out.astype(float)


def _injury_days_per_minute_obs(df):
    name = "injury_days_per_minute_obs"
    inj_prefix = "inj_days_out"
    min_prefix = "minutes"
    if not (_has_cols(df, _slot_cols(inj_prefix)) and _has_cols(df, _slot_cols(min_prefix))):
        return _nan_series(df, name)
    I = _matrix(df, inj_prefix)
    Mn = _matrix(df, min_prefix)
    paired = ~np.isnan(I) & ~np.isnan(Mn)
    mean_inj = pd.DataFrame(np.where(paired, I, np.nan), index=df.index).mean(axis=1, skipna=True)
    mean_min = pd.DataFrame(np.where(paired, Mn, np.nan), index=df.index).mean(axis=1, skipna=True)
    out = mean_inj / mean_min.where(mean_min != 0)
    out.name = name
    return out.astype(float)


def _clean_sheet_rate_mean_obs(df):
    name = "clean_sheet_rate_mean_obs"
    prefix = "clean_sheet_rate"
    if not _has_cols(df, _slot_cols(prefix)):
        return _nan_series(df, name)
    res = pd.DataFrame(_matrix(df, prefix), index=df.index).mean(axis=1, skipna=True)
    res.name = name
    return res.astype(float)


def build_derived_features(df):
    parts = [
        _save_rate_slope_obs(df),
        _prevented_goals_mean_obs(df),
        _prevented_per_xg_faced_obs(df),
        _save_rate_consistency_obs(df),
        _tier_movement_obs(df),
        _market_value_log_growth_obs(df),
        _passes_per90_cv_obs(df),
        _paid_transfer_share_s1(df),
        _injury_days_per_minute_obs(df),
        _clean_sheet_rate_mean_obs(df),
    ]
    out = pd.concat(parts, axis=1)
    out.index = df.index
    return out