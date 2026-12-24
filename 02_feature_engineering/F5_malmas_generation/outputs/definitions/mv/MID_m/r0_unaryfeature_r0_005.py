def _season_matrix(df, cols):
    """Return an (n_rows x n_slots) float DataFrame; missing columns become NaN."""
    series = []
    for c in cols:
        if c in df.columns:
            series.append(pd.to_numeric(df[c], errors="coerce").astype(float))
        else:
            series.append(pd.Series(np.nan, index=df.index, dtype=float))
    mat = pd.concat(series, axis=1)
    mat.columns = list(range(len(cols)))
    mat.index = df.index
    return mat.astype(float)


def _ols_slope_time_neg_k(mat, min_n=2):
    """Least-squares slope of values against time t = -k (k = 1..K, slot s1 = k=1)."""
    M = mat.values.astype(float)
    k = np.arange(1, M.shape[1] + 1, dtype=float)
    X = np.broadcast_to(-k, M.shape)
    valid = ~np.isnan(M)
    n = valid.sum(axis=1).astype(float)
    Y = np.where(valid, M, 0.0)
    Xv = np.where(valid, X, 0.0)
    sx = Xv.sum(axis=1)
    sy = Y.sum(axis=1)
    sxy = (Xv * Y).sum(axis=1)
    sxx = (Xv * Xv).sum(axis=1)
    denom = n * sxx - sx ** 2
    numer = n * sxy - sx * sy
    ok = (n >= min_n) & (denom != 0)
    safe_denom = np.where(ok, denom, 1.0)
    slope = np.where(ok, numer / safe_denom, np.nan)
    return pd.Series(slope, index=mat.index)


def _oldest_observed(mat):
    """Return the non-null value in the highest-index (oldest) slot per row."""
    M = mat.values.astype(float)
    n_rows, K = M.shape
    valid = ~np.isnan(M)
    has = valid.any(axis=1)
    last_idx = (K - 1) - np.argmax(valid[:, ::-1], axis=1)
    rows = np.arange(n_rows)
    oldest = np.where(has, M[rows, last_idx], np.nan)
    return pd.Series(oldest, index=mat.index)


def _derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_log_trend_slope
    mv_cols = [f"mv_season_end_eur_s{i}" for i in range(1, 6)]
    mv = _season_matrix(df, mv_cols)
    Mv = mv.values
    pos = Mv > 0
    log_mv = np.where(pos, np.log(np.where(pos, Mv, 1.0)), np.nan)
    log_mv = pd.DataFrame(log_mv, index=df.index)
    out["mv_log_trend_slope"] = _ols_slope_time_neg_k(log_mv, min_n=2)

    # 2. league_tier_move_from_oldest
    tier_cols = [f"tier_s{i}" for i in range(1, 6)]
    tier = _season_matrix(df, tier_cols)
    most_recent = tier.iloc[:, 0]
    oldest = _oldest_observed(tier)
    n_obs = tier.notna().sum(axis=1)
    move = most_recent - oldest
    move = move.where((n_obs >= 2) & most_recent.notna())
    out["league_tier_move_from_oldest"] = move

    # 3. club_tier_observed_mean
    club_cols = [f"club_tier_s{i}" for i in range(1, 6)]
    club = _season_matrix(df, club_cols)
    out["club_tier_observed_mean"] = club.mean(axis=1, skipna=True)

    # 4. minutes_workload_cv
    min_cols = [f"minutes_s{i}" for i in range(1, 6)]
    minutes = _season_matrix(df, min_cols)
    n_min = minutes.notna().sum(axis=1)
    m_mean = minutes.mean(axis=1, skipna=True)
    m_std = minutes.std(axis=1, ddof=0, skipna=True)
    valid_cv = (n_min >= 2) & m_mean.notna() & (m_mean != 0)
    safe_mean = m_mean.where(m_mean != 0)
    cv = (m_std / safe_mean).where(valid_cv)
    out["minutes_workload_cv"] = cv

    # 5. injury_days_observed_mean
    inj_cols = [f"inj_days_out_s{i}" for i in range(1, 6)]
    inj = _season_matrix(df, inj_cols)
    out["injury_days_observed_mean"] = inj.mean(axis=1, skipna=True)

    # 6. age_s1_squared_dev_from_peak
    if "age_s1" in df.columns:
        age = pd.to_numeric(df["age_s1"], errors="coerce").astype(float)
    else:
        age = pd.Series(np.nan, index=df.index, dtype=float)
    out["age_s1_squared_dev_from_peak"] = (age - 27.0) ** 2

    # 7. xA_per90_trend_slope
    xa_cols = [f"xA per 90_s{i}" for i in range(1, 6)]
    xa = _season_matrix(df, xa_cols)
    out["xA_per90_trend_slope"] = _ols_slope_time_neg_k(xa, min_n=2)

    # 8. defensive_duel_win_rate_volatility
    dd_cols = [f"Defensive duels won, %_s{i}" for i in range(1, 6)]
    dd = _season_matrix(df, dd_cols)
    n_dd = dd.notna().sum(axis=1)
    dd_std = dd.std(axis=1, ddof=0, skipna=True)
    out["defensive_duel_win_rate_volatility"] = dd_std.where(n_dd >= 2)

    # 9. log1p_career_peak_fee
    fee_col = "tm_prior_max_fee_eur_s1"
    if fee_col in df.columns:
        fee = pd.to_numeric(df[fee_col], errors="coerce").astype(float)
    else:
        fee = pd.Series(np.nan, index=df.index, dtype=float)
    fee_vals = fee.values
    valid_fee = fee_vals >= 0
    log_fee = np.where(valid_fee, np.log1p(np.where(valid_fee, fee_vals, 0.0)), np.nan)
    out["log1p_career_peak_fee"] = pd.Series(log_fee, index=df.index)

    return out


def engineer_features(df):
    return _derive_features(df)