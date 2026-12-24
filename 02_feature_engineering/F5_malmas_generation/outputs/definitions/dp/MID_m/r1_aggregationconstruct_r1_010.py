def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, prefix, n_slots=5):
    cols = []
    for k in range(1, n_slots + 1):
        cols.append(_numeric_series(df, f"{prefix}_s{k}").to_numpy(dtype=float))
    return np.column_stack(cols)


def _masked_mean(mat):
    valid = ~np.isnan(mat)
    total = np.where(valid, mat, 0.0).sum(axis=1)
    count = valid.sum(axis=1)
    safe_count = np.where(count > 0, count, 1)
    return np.where(count > 0, total / safe_count, np.nan)


def _trend_slope(mat):
    n_slots = mat.shape[1]
    t = -np.arange(1, n_slots + 1, dtype=float)
    valid = ~np.isnan(mat)
    vf = valid.astype(float)
    y = np.where(valid, mat, 0.0)
    n = valid.sum(axis=1)
    n_safe = np.where(n > 0, n, 1)
    tbar = (vf * t).sum(axis=1) / n_safe
    ybar = y.sum(axis=1) / n_safe
    dt = t[None, :] - tbar[:, None]
    dy = y - ybar[:, None]
    sxy = (vf * dt * dy).sum(axis=1)
    sxx = (vf * dt ** 2).sum(axis=1)
    sxx_safe = np.where(sxx > 0, sxx, 1.0)
    slope = sxy / sxx_safe
    return np.where((n >= 2) & (sxx > 0), slope, np.nan)


def _sample_std(mat):
    valid = ~np.isnan(mat)
    vf = valid.astype(float)
    y = np.where(valid, mat, 0.0)
    n = valid.sum(axis=1)
    n_safe = np.where(n > 0, n, 1)
    mean = y.sum(axis=1) / n_safe
    ss = (vf * (y - mean[:, None]) ** 2).sum(axis=1)
    dof = np.where(n - 1 > 0, n - 1, 1)
    std = np.sqrt(ss / dof)
    return np.where(n >= 2, std, np.nan)


def _product_over_100(a_mat, b_mat):
    prod = a_mat * b_mat / 100.0
    return prod


def _required_present(df, cols):
    return all(c in df.columns for c in cols)


def _derive_all_features(df):
    out = {}

    # 1. Progressive runs trend slope
    pr = _slot_matrix(df, "Progressive runs per 90")
    out["progressive_runs_trend_slope"] = _trend_slope(pr)

    # 2. Completed passes per 90 history mean
    passes = _slot_matrix(df, "Passes per 90")
    acc = _slot_matrix(df, "Accurate passes, %")
    out["completed_passes_per90_history_mean"] = _masked_mean(_product_over_100(passes, acc))

    # 3. Aerial duels won per 90 history mean
    aerial = _slot_matrix(df, "Aerial duels per 90")
    aerial_pct = _slot_matrix(df, "Aerial duels won, %")
    out["aerial_duels_won_per90_history_mean"] = _masked_mean(_product_over_100(aerial, aerial_pct))

    # 4. xA recent vs older gap
    xa = _slot_matrix(df, "xA per 90")
    older = _masked_mean(xa[:, 1:])
    out["xa_recent_vs_older_gap"] = np.where(
        ~np.isnan(xa[:, 0]) & ~np.isnan(older), xa[:, 0] - older, np.nan
    )

    # 5. Interception volatility
    intercept = _slot_matrix(df, "Interceptions per 90")
    out["interception_volatility_history"] = _sample_std(intercept)

    # 6. Offensive duel wins per 90 history mean
    off_duels = _slot_matrix(df, "Offensive duels per 90")
    off_pct = _slot_matrix(df, "Offensive duels won, %")
    out["offensive_duel_wins_per90_history_mean"] = _masked_mean(_product_over_100(off_duels, off_pct))

    # 7. Club tier step on move (within-division)
    tier_d = _numeric_series(df, "club_tier_d").to_numpy(dtype=float)
    tier_s1 = _numeric_series(df, "club_tier_s1").to_numpy(dtype=float)
    out["club_tier_step_on_move"] = tier_d - tier_s1

    # 8. Minutes per match history mean
    minutes = _slot_matrix(df, "minutes")
    matches = _slot_matrix(df, "matches")
    valid_m = (~np.isnan(minutes)) & (~np.isnan(matches)) & (matches > 0)
    matches_safe = np.where(valid_m, matches, np.nan)
    mpm = np.where(valid_m, minutes / matches_safe, np.nan)
    out["minutes_per_match_history_mean"] = _masked_mean(mpm)

    # 9. Goals minus xG per 90 history mean
    goals = _slot_matrix(df, "Goals per 90")
    xg = _slot_matrix(df, "xG per 90")
    out["goals_minus_xg_per90_history_mean"] = _masked_mean(goals - xg)

    return out


def derive_features(df):
    feats = _derive_all_features(df)
    result = pd.DataFrame(feats, index=df.index)
    return result[[
        "progressive_runs_trend_slope",
        "completed_passes_per90_history_mean",
        "aerial_duels_won_per90_history_mean",
        "xa_recent_vs_older_gap",
        "interception_volatility_history",
        "offensive_duel_wins_per90_history_mean",
        "club_tier_step_on_move",
        "minutes_per_match_history_mean",
        "goals_minus_xg_per90_history_mean",
    ]]