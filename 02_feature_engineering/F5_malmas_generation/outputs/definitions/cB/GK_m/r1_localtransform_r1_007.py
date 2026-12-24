_SLOTS = [1, 2, 3, 4, 5]


def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, cols):
    arrays = [_numeric_col(df, c) for c in cols]
    if any(a is None for a in arrays):
        return None
    return np.column_stack([a.to_numpy() for a in arrays])


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _weighted_pct_observed(df, pct_cols, weight_cols, name):
    P = _slot_matrix(df, pct_cols)
    W = _slot_matrix(df, weight_cols)
    if P is None or W is None:
        return _nan_series(df, name)
    valid = ~np.isnan(P) & ~np.isnan(W)
    Pz = np.where(valid, P, 0.0)
    Wz = np.where(valid, W, 0.0)
    num = (Pz * Wz).sum(axis=1)
    den = Wz.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.where((den > 0) & valid.any(axis=1), num / den / 100.0, np.nan)
    return pd.Series(res, index=df.index, name=name, dtype=float)


def _row_mean_observed(df, cols, name):
    M = _slot_matrix(df, cols)
    if M is None:
        return _nan_series(df, name)
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.where(cnt > 0, total / np.where(cnt > 0, cnt, 1), np.nan)
    return pd.Series(res, index=df.index, name=name, dtype=float)


def _long_ball_share_s1(df, name):
    num = _numeric_col(df, "Long passes per 90_s1")
    den = _numeric_col(df, "Passes per 90_s1")
    if num is None or den is None:
        return _nan_series(df, name)
    n = num.to_numpy()
    d = den.to_numpy()
    ok = ~np.isnan(n) & ~np.isnan(d) & (d > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.where(ok, n / np.where(ok, d, 1.0), np.nan)
    return pd.Series(res, index=df.index, name=name, dtype=float)


def _trend_slope_observed(df, cols, name):
    M = _slot_matrix(df, cols)
    if M is None:
        return _nan_series(df, name)
    t_all = np.array([6 - k for k in _SLOTS], dtype=float)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        row = M[i]
        valid = ~np.isnan(row)
        if valid.sum() < 2:
            continue
        x = t_all[valid]
        y = row[valid]
        if np.var(x) == 0:
            continue
        out[i] = np.polyfit(x, y, 1)[0]
    return pd.Series(out, index=df.index, name=name, dtype=float)


def build_keeper_features(df):
    out = {}

    out["pass_completion_volume_weighted_observed"] = _weighted_pct_observed(
        df,
        [f"Accurate passes, %_s{k}" for k in _SLOTS],
        [f"Passes per 90_s{k}" for k in _SLOTS],
        "pass_completion_volume_weighted_observed",
    )

    out["long_ball_share_s1"] = _long_ball_share_s1(df, "long_ball_share_s1")

    out["avg_long_pass_length_mean_observed"] = _row_mean_observed(
        df,
        [f"Average long pass length, m_s{k}" for k in _SLOTS],
        "avg_long_pass_length_mean_observed",
    )

    out["aerial_duels_won_weighted_observed"] = _weighted_pct_observed(
        df,
        [f"Aerial duels won, %_s{k}" for k in _SLOTS],
        [f"Aerial duels per 90_s{k}" for k in _SLOTS],
        "aerial_duels_won_weighted_observed",
    )

    out["save_rate_shots_weighted_observed"] = _weighted_pct_observed(
        df,
        [f"Save rate, %_s{k}" for k in _SLOTS],
        [f"Shots against per 90_s{k}" for k in _SLOTS],
        "save_rate_shots_weighted_observed",
    )

    out["competitive_level_mean_observed"] = _row_mean_observed(
        df,
        [f"tier_s{k}" for k in _SLOTS],
        "competitive_level_mean_observed",
    )

    out["clean_sheet_rate_trend_slope_observed"] = _trend_slope_observed(
        df,
        [f"clean_sheet_rate_s{k}" for k in _SLOTS],
        "clean_sheet_rate_trend_slope_observed",
    )

    out["conceded_goals_trend_slope_observed"] = _trend_slope_observed(
        df,
        [f"Conceded goals per 90_s{k}" for k in _SLOTS],
        "conceded_goals_trend_slope_observed",
    )

    return pd.DataFrame(out, index=df.index)