def _stem_from_base(base_col):
    return base_col[:-3] if base_col.endswith("_s1") else base_col


def _slot_matrix(df, stem):
    n = len(df)
    out = np.full((n, 5), np.nan, dtype=float)
    for k in range(1, 6):
        col = f"{stem}_s{k}"
        if col in df.columns:
            out[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _oldest_observed(mat):
    mask = ~np.isnan(mat)
    oldest = np.full(mat.shape[0], np.nan, dtype=float)
    for j in reversed(range(5)):  # j=4 is s5 (oldest), j=0 is s1 (latest)
        take = np.isnan(oldest) & mask[:, j]
        oldest[take] = mat[take, j]
    return oldest


def _time_index():
    # t = 6 - k for k = 1..5 -> [5, 4, 3, 2, 1]
    return np.array([5.0, 4.0, 3.0, 2.0, 1.0])


def _ls_slope(mat):
    t = _time_index()
    mask = (~np.isnan(mat)).astype(float)
    y = np.where(mask > 0, mat, 0.0)
    n = mask.sum(axis=1)
    St = (mask * t).sum(axis=1)
    Sy = y.sum(axis=1)
    Stt = (mask * t * t).sum(axis=1)
    Sty = (y * t).sum(axis=1)
    denom = n * Stt - St ** 2
    valid = (n >= 2) & (denom > 0)
    denom_safe = np.where(valid, denom, 1.0)
    slope = (n * Sty - St * Sy) / denom_safe
    return np.where(valid, slope, np.nan)


def _sample_std(mat):
    mask = (~np.isnan(mat)).astype(float)
    y = np.where(mask > 0, mat, 0.0)
    n = mask.sum(axis=1)
    Sx = y.sum(axis=1)
    Sxx = (y * y).sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    denom = np.where(n > 1, n - 1.0, 1.0)
    var = (Sxx - Sx ** 2 / n_safe) / denom
    var = np.maximum(var, 0.0)
    std = np.sqrt(var)
    return np.where(n >= 2, std, np.nan)


def _observed_mean(mat):
    mask = (~np.isnan(mat)).astype(float)
    y = np.where(mask > 0, mat, 0.0)
    n = mask.sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    return np.where(n >= 1, y.sum(axis=1) / n_safe, np.nan)


def _log1p_observed_mean(mat):
    valid = (~np.isnan(mat)) & (mat > -1.0)
    safe = np.where(valid, mat, 0.0)
    logv = np.log1p(safe)
    cnt = valid.sum(axis=1).astype(float)
    total = np.where(valid, logv, 0.0).sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)
    return np.where(cnt >= 1, total / cnt_safe, np.nan)


def _log_growth_oldest_to_s1(mat):
    s1 = mat[:, 0]
    oldest = _oldest_observed(mat)
    count = (~np.isnan(mat)).sum(axis=1)
    valid = (count >= 2) & (s1 > 0) & (oldest > 0)
    a = np.where(valid, s1, 1.0)
    b = np.where(valid, oldest, 1.0)
    return np.where(valid, np.log(a) - np.log(b), np.nan)


def _tier_step_oldest_to_s1(mat):
    s1 = mat[:, 0]
    oldest = _oldest_observed(mat)
    count = (~np.isnan(mat)).sum(axis=1)
    valid = (count >= 2) & (~np.isnan(s1)) & (~np.isnan(oldest))
    return np.where(valid, s1 - oldest, np.nan)


def _share_of_peak(mat):
    s1 = mat[:, 0]
    mask = ~np.isnan(mat)
    count = mask.sum(axis=1)
    m_obs = np.where(mask, mat, -np.inf)
    mx = m_obs.max(axis=1)
    valid = (~np.isnan(s1)) & (count >= 1) & np.isfinite(mx) & (mx > 0)
    mx_safe = np.where(valid, mx, 1.0)
    s1_safe = np.where(valid, s1, 0.0)
    return np.where(valid, s1_safe / mx_safe, np.nan)


def derive_features(df):
    """
    Derive player-level trajectory features from slot columns s1..s5
    (s1 = most recent, s5 = oldest). Missing values are left as NaN.
    Returns a DataFrame indexed like the input, containing only derived features.
    Base columns missing from df yield NaN outputs for the affected features.
    """
    idx = df.index

    mv = _slot_matrix(df, _stem_from_base("mv_start_eur_s1"))
    tier = _slot_matrix(df, _stem_from_base("tier_s1"))
    save = _slot_matrix(df, _stem_from_base("Save rate, %"))
    pgp90 = _slot_matrix(df, _stem_from_base("Prevented goals per 90"))
    minutes = _slot_matrix(df, _stem_from_base("minutes_s1"))
    inj = _slot_matrix(df, _stem_from_base("inj_days_out_s1"))
    xga = _slot_matrix(df, _stem_from_base("xG against per 90_s1"))
    shots_against = _slot_matrix(df, _stem_from_base("Shots against per 90_s1"))
    club_tier = _slot_matrix(df, _stem_from_base("club_tier_s1"))

    out = pd.DataFrame(index=idx)
    out["mv_start_log_growth_oldest_to_s1"] = _log_growth_oldest_to_s1(mv)
    out["tier_step_change_oldest_to_s1"] = _tier_step_oldest_to_s1(tier)
    out["save_rate_trend_slope"] = _ls_slope(save)
    out["save_rate_observed_mean"] = _observed_mean(save)
    out["prevented_goals_consistency_std"] = _sample_std(pgp90)
    out["minutes_s1_share_of_peak_observed"] = _share_of_peak(minutes)
    out["inj_days_out_log_observed_mean"] = _log1p_observed_mean(inj)
    out["xg_against_observed_mean"] = _observed_mean(xga)
    out["shots_against_workload_slope"] = _ls_slope(shots_against)
    out["club_tier_step_change_oldest_to_s1"] = _tier_step_oldest_to_s1(club_tier)

    return out