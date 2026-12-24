SLOTS = 5


def _has_slots(df, prefix):
    return all(f"{prefix}_s{k}" in df.columns for k in range(1, SLOTS + 1))


def _slot_matrix(df, prefix):
    n = len(df)
    out = np.full((n, SLOTS), np.nan, dtype=float)
    for k in range(1, SLOTS + 1):
        col = f"{prefix}_s{k}"
        out[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _mean_observed(M):
    counts = (~np.isnan(M)).sum(axis=1)
    sums = np.nansum(M, axis=1)
    return np.where(counts > 0, sums / np.maximum(counts, 1), np.nan)


def _progressive_passes_trend_slope(df):
    name = "progressive_passes_trend_slope"
    prefix = "Progressive passes per 90"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    M = _slot_matrix(df, prefix)
    x_all = -np.arange(1, SLOTS + 1, dtype=float)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        mask = ~np.isnan(M[i])
        if mask.sum() < 2:
            continue
        out[i] = np.polyfit(x_all[mask], M[i][mask], 1)[0]
    return pd.Series(out, index=df.index, name=name, dtype=float)


def _xA_per_90_mean_observed(df):
    name = "xA_per_90_mean_observed"
    prefix = "xA per 90"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    M = _slot_matrix(df, prefix)
    return pd.Series(_mean_observed(M), index=df.index, name=name, dtype=float)


def _finishing_overperformance_mean(df):
    name = "finishing_overperformance_mean"
    gp = "Non-penalty goals per 90"
    xp = "xG per 90"
    if not (_has_slots(df, gp) and _has_slots(df, xp)):
        return _nan_series(df, name)
    G = _slot_matrix(df, gp)
    X = _slot_matrix(df, xp)
    D = G - X  # NaN wherever either side is NaN
    return pd.Series(_mean_observed(D), index=df.index, name=name, dtype=float)


def _defensive_duel_win_consistency(df):
    name = "defensive_duel_win_consistency"
    prefix = "Defensive duels won, %"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    M = _slot_matrix(df, prefix)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        vals = M[i][~np.isnan(M[i])]
        if vals.size < 2:
            continue
        out[i] = np.std(vals, ddof=1)
    return pd.Series(out, index=df.index, name=name, dtype=float)


def _progressive_pass_accuracy_mean(df):
    name = "progressive_pass_accuracy_mean"
    prefix = "Accurate progressive passes, %"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    M = _slot_matrix(df, prefix)
    return pd.Series(_mean_observed(M), index=df.index, name=name, dtype=float)


def _minutes_mean_observed(df):
    name = "minutes_mean_observed"
    prefix = "minutes"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    M = _slot_matrix(df, prefix)
    return pd.Series(_mean_observed(M), index=df.index, name=name, dtype=float)


def _injury_days_out_mean_observed(df):
    name = "injury_days_out_mean_observed"
    prefix = "inj_days_out"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    M = _slot_matrix(df, prefix)
    return pd.Series(_mean_observed(M), index=df.index, name=name, dtype=float)


def _league_tier_movement(df):
    name = "league_tier_movement"
    prefix = "tier"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    T = _slot_matrix(df, prefix)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        row = T[i]
        observed = np.where(~np.isnan(row))[0]
        if observed.size < 2 or np.isnan(row[0]):
            continue
        k_old = observed.max()  # zero-based index of oldest observed slot
        if k_old == 0:
            continue
        out[i] = row[k_old] - row[0]
    return pd.Series(out, index=df.index, name=name, dtype=float)


def _log_market_value_growth(df):
    name = "log_market_value_growth"
    prefix = "mv_start_eur"
    if not _has_slots(df, prefix):
        return _nan_series(df, name)
    V = _slot_matrix(df, prefix)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        row = V[i]
        observed = np.where(~np.isnan(row))[0]
        if observed.size < 2 or np.isnan(row[0]):
            continue
        k_old = observed.max()
        if k_old == 0:
            continue
        recent, old = row[0], row[k_old]
        if recent > 0 and old > 0:
            out[i] = math.log(recent / old)
    return pd.Series(out, index=df.index, name=name, dtype=float)


def derive_player_features(df):
    parts = [
        _progressive_passes_trend_slope(df),
        _xA_per_90_mean_observed(df),
        _finishing_overperformance_mean(df),
        _defensive_duel_win_consistency(df),
        _progressive_pass_accuracy_mean(df),
        _minutes_mean_observed(df),
        _injury_days_out_mean_observed(df),
        _league_tier_movement(df),
        _log_market_value_growth(df),
    ]
    return pd.concat(parts, axis=1)