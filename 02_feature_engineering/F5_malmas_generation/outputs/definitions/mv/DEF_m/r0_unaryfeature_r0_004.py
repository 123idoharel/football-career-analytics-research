_SLOT_COUNT = 5
_SLOT_X = -np.arange(1, _SLOT_COUNT + 1, dtype=float)


def _slot_prefix(base_col):
    return base_col[:-3] if base_col.endswith("_s1") else base_col


def _slot_matrix(df, base_col):
    """Return an (n_rows, 5) float matrix for slots k=1..5, or None if no slot column exists."""
    prefix = _slot_prefix(base_col)
    n = len(df)
    mat = np.full((n, _SLOT_COUNT), np.nan, dtype=float)
    found = False
    for k in range(1, _SLOT_COUNT + 1):
        col = f"{prefix}_s{k}"
        if col in df.columns:
            found = True
            mat[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return mat if found else None


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _slope_per_row(mat, log_transform=False):
    n = mat.shape[0]
    res = np.full(n, np.nan, dtype=float)
    for i in range(n):
        row = mat[i]
        mask = np.isfinite(row)
        if log_transform:
            mask &= row > 0
        if mask.sum() < 2:
            continue
        y = row[mask]
        if log_transform:
            y = np.log(y)
        res[i] = np.polyfit(_SLOT_X[mask], y, 1)[0]
    return res


def _observed_stats(mat):
    mask = np.isfinite(mat)
    count = mask.sum(axis=1)
    total = np.where(mask, mat, 0.0).sum(axis=1)
    mean = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    return mask, count, total, mean


def _feature_mv_log_trend_slope_observed(df):
    mat = _slot_matrix(df, "mv_season_end_eur_s1")
    if mat is None:
        return _nan_series(df, "mv_log_trend_slope_observed")
    vals = _slope_per_row(mat, log_transform=True)
    return pd.Series(vals, index=df.index, name="mv_log_trend_slope_observed")


def _feature_def_duel_win_mean_observed(df):
    mat = _slot_matrix(df, "Defensive duels won, %_s1")
    if mat is None:
        return _nan_series(df, "def_duel_win_mean_observed")
    _, _, _, mean = _observed_stats(mat)
    return pd.Series(mean, index=df.index, name="def_duel_win_mean_observed")


def _feature_def_duel_win_trend_slope(df):
    mat = _slot_matrix(df, "Defensive duels won, %_s1")
    if mat is None:
        return _nan_series(df, "def_duel_win_trend_slope")
    vals = _slope_per_row(mat, log_transform=False)
    return pd.Series(vals, index=df.index, name="def_duel_win_trend_slope")


def _feature_tier_change_since_oldest_observed(df):
    mat = _slot_matrix(df, "tier_s1")
    if mat is None:
        return _nan_series(df, "tier_change_since_oldest_observed")
    n = mat.shape[0]
    res = np.full(n, np.nan, dtype=float)
    for i in range(n):
        row = mat[i]
        obs_idx = np.where(np.isfinite(row))[0]
        if obs_idx.size < 2:
            continue
        recent = row[obs_idx[0]]   # smallest k observed
        oldest = row[obs_idx[-1]]  # largest k observed
        res[i] = recent - oldest
    return pd.Series(res, index=df.index, name="tier_change_since_oldest_observed")


def _feature_inj_days_out_cumulative_observed(df):
    mat = _slot_matrix(df, "inj_days_out_s1")
    if mat is None:
        return _nan_series(df, "inj_days_out_cumulative_observed")
    _, count, total, _ = _observed_stats(mat)
    res = np.where(count > 0, total, np.nan)
    return pd.Series(res, index=df.index, name="inj_days_out_cumulative_observed")


def _feature_minutes_mean_observed(df):
    mat = _slot_matrix(df, "minutes_s1")
    if mat is None:
        return _nan_series(df, "minutes_mean_observed")
    _, _, _, mean = _observed_stats(mat)
    return pd.Series(mean, index=df.index, name="minutes_mean_observed")


def _feature_interceptions_consistency_cv(df):
    mat = _slot_matrix(df, "Interceptions per 90_s1")
    if mat is None:
        return _nan_series(df, "interceptions_consistency_cv")
    n = mat.shape[0]
    res = np.full(n, np.nan, dtype=float)
    for i in range(n):
        vals = mat[i][np.isfinite(mat[i])]
        if vals.size < 2:
            continue
        m = vals.mean()
        if m == 0:
            continue
        s = vals.std(ddof=0)
        res[i] = s / m
    return pd.Series(res, index=df.index, name="interceptions_consistency_cv")


def _feature_mv_log_level_mean_observed(df):
    mat = _slot_matrix(df, "mv_season_end_eur_s1")
    if mat is None:
        return _nan_series(df, "mv_log_level_mean_observed")
    log_mat = np.full(mat.shape, np.nan, dtype=float)
    pos = np.isfinite(mat) & (mat > 0)
    log_mat[pos] = np.log(mat[pos])
    _, _, _, mean = _observed_stats(log_mat)
    return pd.Series(mean, index=df.index, name="mv_log_level_mean_observed")


def _feature_club_tier_mean_observed(df):
    mat = _slot_matrix(df, "club_tier_s1")
    if mat is None:
        return _nan_series(df, "club_tier_mean_observed")
    _, _, _, mean = _observed_stats(mat)
    return pd.Series(mean, index=df.index, name="club_tier_mean_observed")


def _feature_def_duel_win_recent_minus_mean(df):
    mat = _slot_matrix(df, "Defensive duels won, %_s1")
    if mat is None:
        return _nan_series(df, "def_duel_win_recent_minus_mean")
    n = mat.shape[0]
    res = np.full(n, np.nan, dtype=float)
    for i in range(n):
        row = mat[i]
        obs = np.isfinite(row)
        if not obs.any():
            continue
        recent = row[0] if np.isfinite(row[0]) else row[np.where(obs)[0][0]]
        res[i] = recent - row[obs].mean()
    return pd.Series(res, index=df.index, name="def_duel_win_recent_minus_mean")


def _feature_pass_length_trend_slope(df):
    mat = _slot_matrix(df, "Average pass length, m_s1")
    if mat is None:
        return _nan_series(df, "pass_length_trend_slope")
    vals = _slope_per_row(mat, log_transform=False)
    return pd.Series(vals, index=df.index, name="pass_length_trend_slope")


def derive_features(df):
    parts = [
        _feature_mv_log_trend_slope_observed(df),
        _feature_def_duel_win_mean_observed(df),
        _feature_def_duel_win_trend_slope(df),
        _feature_tier_change_since_oldest_observed(df),
        _feature_inj_days_out_cumulative_observed(df),
        _feature_minutes_mean_observed(df),
        _feature_interceptions_consistency_cv(df),
        _feature_mv_log_level_mean_observed(df),
        _feature_club_tier_mean_observed(df),
        _feature_def_duel_win_recent_minus_mean(df),
        _feature_pass_length_trend_slope(df),
    ]
    out = pd.concat(parts, axis=1)
    out.index = df.index
    return out