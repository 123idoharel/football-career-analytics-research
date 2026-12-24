_SLOT_COUNT = 5


def _to_float_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _slot_matrix(df, prefix, suffix_fmt="_s{k}"):
    # Column j of the returned matrix corresponds to slot k = j + 1 (s1 = most recent).
    cols = [_to_float_series(df, prefix + suffix_fmt.format(k=k))
            for k in range(1, _SLOT_COUNT + 1)]
    return np.column_stack(cols) if len(cols) else np.empty((len(df), 0))


def _slot_stats(M):
    mask = ~np.isnan(M)
    n = mask.sum(axis=1).astype(float)
    Y = np.where(mask, M, 0.0)
    Sy = Y.sum(axis=1)
    Sq = (Y ** 2).sum(axis=1)
    return mask, n, Sy, Sq


def _trend_slope(M):
    # Closed-form least-squares slope of y on x = -k over observed slots.
    k = np.arange(1, _SLOT_COUNT + 1, dtype=float)
    x = -k
    mask, n, Sy, _ = _slot_stats(M)
    Xm = np.where(mask, x[None, :], 0.0)
    Y = np.where(mask, M, 0.0)
    Sx = Xm.sum(axis=1)
    Sxy = (Xm * Y).sum(axis=1)
    Sxx = (Xm ** 2).sum(axis=1)
    slope = np.full(M.shape[0], np.nan)
    denom = n * Sxx - Sx ** 2
    ok = (n >= 2) & (denom != 0)
    slope[ok] = (n[ok] * Sxy[ok] - Sx[ok] * Sy[ok]) / denom[ok]
    return slope


def _recent_vs_own_mean(M):
    # Slot 1 divided by the mean of observed slots (slot 1 included).
    mask, n, Sy, _ = _slot_stats(M)
    s1 = M[:, 0]
    mean = Sy / np.maximum(n, 1.0)
    out = np.full(M.shape[0], np.nan)
    valid = (~np.isnan(s1)) & (n >= 1) & (mean > 0)
    out[valid] = s1[valid] / mean[valid]
    return out


def _log_change_oldest_to_recent(M):
    mask, n, _, _ = _slot_stats(M)
    s1 = M[:, 0]
    old = np.full(M.shape[0], np.nan)
    found = np.zeros(M.shape[0], dtype=bool)
    for j in range(M.shape[1] - 1, -1, -1):
        take = (~found) & (~np.isnan(M[:, j]))
        old[take] = M[take, j]
        found |= take
    out = np.full(M.shape[0], np.nan)
    valid = (n >= 2) & (~np.isnan(s1)) & (~np.isnan(old)) & (s1 > 0) & (old > 0)
    out[valid] = np.log(s1[valid] / old[valid])
    return out


def _coefficient_of_variation(M):
    # Sample std (ddof=1) divided by mean over observed slots.
    mask, n, Sy, Sq = _slot_stats(M)
    mean = Sy / np.maximum(n, 1.0)
    var_num = Sq - (Sy ** 2) / np.maximum(n, 1.0)
    var = var_num / np.maximum(n - 1.0, 1.0)
    std = np.sqrt(np.maximum(var, 0.0))
    out = np.full(M.shape[0], np.nan)
    valid = (n >= 2) & (mean > 0)
    out[valid] = std[valid] / mean[valid]
    return out


def derive_features(df):
    n_rows = len(df)
    prefix_map = {
        "progressive_passes": "Progressive passes per 90",
        "key_passes": "Key passes per 90",
        "prog_pass_acc": "Accurate progressive passes, %",
        "xg": "xG per 90",
        "interceptions": "Interceptions per 90",
        "succ_attacking": "Successful attacking actions per 90",
        "succ_defensive": "Successful defensive actions per 90",
        "dribble_pct": "Successful dribbles, %",
        "minutes": "minutes",
    }
    # Suffix pattern: " _s<k>" for names with spaces, "_s<k>" for minutes.
    def mat(prefix_key):
        base = prefix_map[prefix_key]
        sep = "_s" if prefix_key == "minutes" else "_s"
        cols = [_to_float_series(df, base + "_s" + str(k)) for k in range(1, _SLOT_COUNT + 1)]
        return np.column_stack(cols)

    # Use exact base column names from the specification.
    M_prog = mat("progressive_passes")
    M_key = mat("key_passes")
    M_pacc = mat("prog_pass_acc")
    M_xg = mat("xg")
    M_int = mat("interceptions")
    M_att = mat("succ_attacking")
    M_def = mat("succ_defensive")
    M_drb = mat("dribble_pct")
    M_min = mat("minutes")

    features = {
        "progressive_passes_recent_vs_own_mean": _recent_vs_own_mean(M_prog),
        "progressive_passes_log_change": _log_change_oldest_to_recent(M_prog),
        "key_passes_trend_slope": _trend_slope(M_key),
        "progressive_pass_accuracy_trend_slope": _trend_slope(M_pacc),
        "xg_per_90_recent_vs_own_mean": _recent_vs_own_mean(M_xg),
        "interceptions_trend_slope": _trend_slope(M_int),
        "successful_attacking_actions_cv": _coefficient_of_variation(M_att),
        "successful_defensive_actions_recent_vs_own_mean": _recent_vs_own_mean(M_def),
        "dribble_success_trend_slope": _trend_slope(M_drb),
        "minutes_trend_slope": _trend_slope(M_min),
    }

    result = pd.DataFrame(features, index=df.index)
    return result