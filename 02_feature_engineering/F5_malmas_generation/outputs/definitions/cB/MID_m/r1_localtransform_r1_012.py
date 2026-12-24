def _slot_matrix(df, prefix, n_slots=5):
    n = len(df.index)
    cols = []
    for k in range(1, n_slots + 1):
        name = f"{prefix}{k}"
        if name in df.columns:
            vals = pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
        else:
            vals = np.full(n, np.nan)
        cols.append(vals)
    M = np.column_stack(cols) if n > 0 else np.empty((0, n_slots))
    M = np.where(np.isfinite(M), M, np.nan)
    return M


def _pool(M):
    flat = M[np.isfinite(M)]
    return np.sort(flat)


def _pct_rank(M, pool):
    out = np.full(M.shape, np.nan)
    if pool.size == 0:
        return out
    mask = np.isfinite(M)
    out[mask] = np.searchsorted(pool, M[mask], side="right") / pool.size
    return out


def _row_mean(M):
    if M.shape[0] == 0:
        return np.array([], dtype=float)
    return pd.DataFrame(M).mean(axis=1, skipna=True).to_numpy(dtype=float)


def _first_last_observed(M):
    obs = np.isfinite(M)
    n_rows, n_cols = M.shape
    if n_rows == 0:
        return np.array([], dtype=int), np.array([], dtype=int), obs
    first = obs.argmax(axis=1)
    last = n_cols - 1 - obs[:, ::-1].argmax(axis=1)
    return first, last, obs


def _progressive_pass_pooled_pctile_mean_obs(df):
    M = _slot_matrix(df, "Progressive passes per 90_s")
    pool = _pool(M)
    P = _pct_rank(M, pool)
    return _row_mean(P)


def _smart_pass_season_zscore_s1(df):
    M = _slot_matrix(df, "Smart passes per 90_s")
    s1 = M[:, 0]
    slot1 = pd.Series(s1).dropna()
    if slot1.shape[0] < 2:
        return np.full(len(df.index), np.nan)
    mu = float(slot1.mean())
    sd = float(slot1.std(ddof=1))
    if not np.isfinite(sd) or sd == 0:
        return np.full(len(df.index), np.nan)
    return (s1 - mu) / sd


def _through_pass_outlier_tag_obs(df):
    M = _slot_matrix(df, "Through passes per 90_s")
    pool = _pool(M)
    n = M.shape[0]
    if pool.size == 0:
        return np.full(n, np.nan)
    thr = float(np.quantile(pool, 0.95))
    obs = np.isfinite(M)
    exceed = np.where(obs, M > thr, False).any(axis=1)
    any_obs = obs.any(axis=1)
    return np.where(any_obs, exceed.astype(float), np.nan)


def _key_pass_log1p_mean_obs(df):
    M = _slot_matrix(df, "Key passes per 90_s")
    safe = np.where(M > -1, M, np.nan)
    L = np.log1p(safe)
    return _row_mean(L)


def _defensive_duel_rank_change_obs(df):
    M = _slot_matrix(df, "Defensive duels won, %_s")
    pool = _pool(M)
    P = _pct_rank(M, pool)
    n = M.shape[0]
    first, last, obs = _first_last_observed(M)
    count = obs.sum(axis=1)
    rows = np.arange(n)
    change = P[rows, first] - P[rows, last]
    return np.where(count >= 2, change, np.nan)


def _interceptions_robust_z_mean_obs(df):
    M = _slot_matrix(df, "Interceptions per 90_s")
    pool = _pool(M)
    if pool.size == 0:
        return np.full(M.shape[0], np.nan)
    med = float(np.median(pool))
    mad = float(np.median(np.abs(pool - med)))
    scale = 1.4826 * mad
    if not np.isfinite(scale) or scale == 0:
        return np.full(M.shape[0], np.nan)
    Z = (M - med) / scale
    return _row_mean(Z)


def _minutes_log_share_observed(df):
    M = _slot_matrix(df, "minutes_s")
    mean_min = _row_mean(M)
    safe = np.where(mean_min > -1, mean_min, np.nan)
    return np.log1p(safe) / np.log1p(5400.0)


def _dribble_success_pooled_pctile_s1(df):
    M = _slot_matrix(df, "Successful dribbles, %_s")
    pool = _pool(M)
    P = _pct_rank(M, pool)
    return P[:, 0]


def build_derived_features(df):
    out = {
        "progressive_pass_pooled_pctile_mean_obs": _progressive_pass_pooled_pctile_mean_obs(df),
        "smart_pass_season_zscore_s1": _smart_pass_season_zscore_s1(df),
        "through_pass_outlier_tag_obs": _through_pass_outlier_tag_obs(df),
        "key_pass_log1p_mean_obs": _key_pass_log1p_mean_obs(df),
        "defensive_duel_rank_change_obs": _defensive_duel_rank_change_obs(df),
        "interceptions_robust_z_mean_obs": _interceptions_robust_z_mean_obs(df),
        "minutes_log_share_observed": _minutes_log_share_observed(df),
        "dribble_success_pooled_pctile_s1": _dribble_success_pooled_pctile_s1(df),
    }
    return pd.DataFrame(out, index=df.index)