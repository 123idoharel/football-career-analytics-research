SLOTS = [1, 2, 3, 4, 5]


def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base):
    cols = {k: f"{base}_s{k}" for k in SLOTS}
    if not any(c in df.columns for c in cols.values()):
        return None
    out = pd.DataFrame(index=df.index)
    for k, c in cols.items():
        out[k] = _col(df, c)
    return out


def _safe_div(num, den):
    den = den.where(den != 0)
    return num / den


def _trend_slope(df):
    Y = _slot_frame(df, "Progressive passes per 90")
    if Y is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    mask = Y.notna().to_numpy(dtype=float)
    vals = np.nan_to_num(Y.to_numpy(dtype=float), nan=0.0)
    t = -np.array(SLOTS, dtype=float)
    n = mask.sum(axis=1)
    St = (mask * t).sum(axis=1)
    Sy = (mask * vals).sum(axis=1)
    Sty = (mask * t * vals).sum(axis=1)
    Stt = (mask * t ** 2).sum(axis=1)
    denom = n * Stt - St ** 2
    num = n * Sty - St * Sy
    slope = np.full(len(n), np.nan)
    valid = (n >= 2) & (denom != 0)
    np.divide(num, denom, out=slope, where=valid)
    return pd.Series(slope, index=df.index, dtype=float)


def _xg_peak_gap(df):
    Y = _slot_frame(df, "xG per 90")
    if Y is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    M = Y.max(axis=1, skipna=True)
    return M - _col(df, "xG per 90_s1")


def _smart_passes_zscore(df):
    Y = _slot_frame(df, "Smart passes per 90")
    if Y is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    mean = Y.mean(axis=1, skipna=True)
    std = Y.std(axis=1, ddof=1, skipna=True)
    std = std.where(std != 0)
    return (_col(df, "Smart passes per 90_s1") - mean) / std


def _tier_step(df):
    return _col(df, "tier_s1") - _col(df, "tier_d")


def _club_tier_step(df):
    return _col(df, "club_tier_s1") - _col(df, "club_tier_d")


def _dribble_volatility(df):
    Y = _slot_frame(df, "Successful dribbles, %")
    if Y is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return Y.std(axis=1, ddof=1, skipna=True)


def _minutes_per_match(df):
    return _safe_div(_col(df, "minutes_s1"), _col(df, "matches_s1"))


def _injury_recurrence_share(df):
    Y = _slot_frame(df, "inj_count")
    if Y is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    n_obs = Y.notna().sum(axis=1).astype(float)
    n_pos = ((Y > 0) & Y.notna()).sum(axis=1).astype(float)
    return _safe_div(n_pos, n_obs.where(n_obs != 0))


def _attack_defence_ratio(df):
    return _safe_div(
        _col(df, "Successful attacking actions per 90_s1"),
        _col(df, "Successful defensive actions per 90_s1"),
    )


def _accurate_passes_volatility(df):
    Y = _slot_frame(df, "Accurate passes, %")
    if Y is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    arr = Y[[5, 4, 3, 2, 1]].to_numpy(dtype=float)
    out = np.full(arr.shape[0], np.nan)
    for i, row in enumerate(arr):
        obs = row[~np.isnan(row)]
        if obs.size < 2:
            continue
        out[i] = np.mean(np.abs(np.diff(obs)))
    return pd.Series(out, index=df.index, dtype=float)


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["prog_passes_trend_slope"] = _trend_slope(df)
    result["xg_peak_to_recent_gap"] = _xg_peak_gap(df)
    result["smart_passes_self_zscore_s1"] = _smart_passes_zscore(df)
    result["tier_step_change"] = _tier_step(df)
    result["club_tier_step_change"] = _club_tier_step(df)
    result["dribble_success_volatility"] = _dribble_volatility(df)
    result["minutes_per_match_s1"] = _minutes_per_match(df)
    result["injury_recurrence_share"] = _injury_recurrence_share(df)
    result["attack_to_defence_action_ratio_s1"] = _attack_defence_ratio(df)
    result["accurate_passes_volatility"] = _accurate_passes_volatility(df)
    return result