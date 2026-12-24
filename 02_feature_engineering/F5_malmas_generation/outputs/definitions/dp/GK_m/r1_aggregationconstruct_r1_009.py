def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _slot_matrix(df, cols):
    mats = [_numeric_column(df, c) for c in cols]
    return np.column_stack(mats) if mats else np.empty((len(df), 0))


def _safe_div(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    valid = np.isfinite(num) & np.isfinite(den) & (den != 0)
    out = np.full(num.shape, np.nan)
    np.divide(num, den, out=out, where=valid)
    return out


def _recency_weighted_mean(M):
    if M.shape[1] == 0:
        return np.full(M.shape[0], np.nan)
    w = np.array([0.6 ** k for k in range(M.shape[1])], dtype=float)
    mask = ~np.isnan(M)
    W = np.where(mask, w[None, :], 0.0)
    Mz = np.where(mask, M, 0.0)
    num = (Mz * W).sum(axis=1)
    den = W.sum(axis=1)
    return _safe_div(num, den)


def _recent_vs_history(M):
    if M.shape[1] < 2:
        return np.full(M.shape[0], np.nan)
    s1 = M[:, 0]
    older = M[:, 1:]
    omask = ~np.isnan(older)
    cnt = omask.sum(axis=1).astype(float)
    total = np.where(omask, older, 0.0).sum(axis=1)
    hist_mean = _safe_div(total, cnt)
    return np.where(np.isfinite(s1) & np.isfinite(hist_mean), s1 - hist_mean, np.nan)


def _observed_cv(M):
    if M.shape[1] == 0:
        return np.full(M.shape[0], np.nan)
    mask = ~np.isnan(M)
    n = mask.sum(axis=1).astype(float)
    total = np.where(mask, M, 0.0).sum(axis=1)
    mean = _safe_div(total, n)
    dev = np.where(mask, M - np.where(np.isfinite(mean), mean, 0.0)[:, None], 0.0)
    var = _safe_div((dev ** 2).sum(axis=1), n - 1.0)
    std = np.where(np.isfinite(var) & (var >= 0), np.sqrt(np.where(np.isfinite(var), np.abs(var), 0.0)), np.nan)
    valid = (n >= 2) & np.isfinite(mean) & (mean > 0) & np.isfinite(std)
    out = np.full(M.shape[0], np.nan)
    np.divide(std, mean, out=out, where=valid)
    return out


def _market_momentum_log_ratio(df):
    a = _numeric_column(df, "mv_pre_transfer_eur")
    b = _numeric_column(df, "mv_season_start_eur_s1")
    valid = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
    a_safe = np.where(valid, a, 1.0)
    b_safe = np.where(valid, b, 1.0)
    return np.where(valid, np.log(a_safe / b_safe), np.nan)


def _career_moves_per_year(df):
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    age = _numeric_column(df, "age_s1")
    years = age - 14.0
    valid = np.isfinite(moves) & np.isfinite(years) & (years > 0)
    years_safe = np.where(valid, years, 1.0)
    return np.where(valid, moves / years_safe, np.nan)


def derive_goalkeeper_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    clean_sheet = _slot_matrix(df, [f"clean_sheet_rate_s{k}" for k in range(1, 6)])
    out["clean_sheet_rate_recency_weighted"] = _recency_weighted_mean(clean_sheet)

    conceded = _slot_matrix(df, [f"Conceded goals per 90_s{k}" for k in range(1, 6)])
    out["conceded_goals_recent_vs_history"] = _recent_vs_history(conceded)

    out["market_value_momentum_log_ratio"] = _market_momentum_log_ratio(df)

    minutes = _slot_matrix(df, [f"minutes_s{k}" for k in range(1, 6)])
    out["minutes_workload_cv_observed"] = _observed_cv(minutes)

    aerial = _slot_matrix(df, [f"Aerial duels per 90_s{k}" for k in range(1, 6)])
    out["aerial_duels_recency_weighted"] = _recency_weighted_mean(aerial)

    pass_acc = _slot_matrix(df, [f"Accurate passes, %_s{k}" for k in range(1, 6)])
    out["accurate_passes_recent_vs_history"] = _recent_vs_history(pass_acc)

    out["career_moves_per_career_year_s1"] = _career_moves_per_year(df)

    shots_against = _slot_matrix(df, [f"Shots against per 90_s{k}" for k in range(1, 6)])
    out["shots_against_recency_weighted_workload"] = _recency_weighted_mean(shots_against)

    aerial_won = _slot_matrix(df, [f"Aerial duels won, %_s{k}" for k in range(1, 6)])
    out["aerial_duels_won_recent_vs_history"] = _recent_vs_history(aerial_won)

    return out