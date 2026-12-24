def _has_base(df, base):
    return any(f"{base}_s{k}" in df.columns for k in range(1, 6))


def _slot_matrix(df, base):
    cols = []
    for k in range(1, 6):
        name = f"{base}_s{k}"
        if name in df.columns:
            cols.append(pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(len(df), np.nan))
    return np.column_stack(cols)


def _single_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _row_mean(M):
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    denom = np.where(cnt > 0, cnt, 1)
    return np.where(cnt > 0, total / denom, np.nan)


def _row_slope(M):
    # t = -k for k in 1..5
    t_all = -np.arange(1, 6, dtype=float)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _clean(arr):
    arr = np.asarray(arr, dtype=float)
    arr[~np.isfinite(arr)] = np.nan
    return arr


def _create_derived_features(df):
    n = len(df)
    result = {}

    # 1. progressive_passes_quality_weighted_mean
    if _has_base(df, "Progressive passes per 90") and _has_base(df, "Accurate progressive passes, %"):
        A = _slot_matrix(df, "Progressive passes per 90")
        B = _slot_matrix(df, "Accurate progressive passes, %")
        prod = np.where(~np.isnan(A) & ~np.isnan(B), A * B / 100.0, np.nan)
        result["progressive_passes_quality_weighted_mean"] = _row_mean(prod)
    else:
        result["progressive_passes_quality_weighted_mean"] = np.full(n, np.nan)

    # 2. xg90_recent_minus_history_mean
    if _has_base(df, "xG per 90"):
        M = _slot_matrix(df, "xG per 90")
        cur = M[:, 0]
        hist_mean = _row_mean(M[:, 1:])
        result["xg90_recent_minus_history_mean"] = cur - hist_mean
        # 3. xg90_trend_slope_recency_obs
        result["xg90_trend_slope_recency_obs"] = _row_slope(M)
    else:
        result["xg90_recent_minus_history_mean"] = np.full(n, np.nan)
        result["xg90_trend_slope_recency_obs"] = np.full(n, np.nan)

    # 4. offensive_duel_win_trend_slope
    if _has_base(df, "Offensive duels won, %"):
        M = _slot_matrix(df, "Offensive duels won, %")
        result["offensive_duel_win_trend_slope"] = _row_slope(M)
    else:
        result["offensive_duel_win_trend_slope"] = np.full(n, np.nan)

    # 5. shot_to_goal_efficiency_mean
    if _has_base(df, "Goals per 90") and _has_base(df, "Shots per 90"):
        G = _slot_matrix(df, "Goals per 90")
        S = _slot_matrix(df, "Shots per 90")
        valid = ~np.isnan(G) & ~np.isnan(S) & (S > 0)
        safe_S = np.where(valid, S, 1.0)
        ratio = np.where(valid, G / safe_S, np.nan)
        result["shot_to_goal_efficiency_mean"] = _row_mean(ratio)
    else:
        result["shot_to_goal_efficiency_mean"] = np.full(n, np.nan)

    # 6. box_touch_trend_slope
    if _has_base(df, "Touches in box per 90"):
        M = _slot_matrix(df, "Touches in box per 90")
        result["box_touch_trend_slope"] = _row_slope(M)
    else:
        result["box_touch_trend_slope"] = np.full(n, np.nan)

    # 7. aerial_duels_won_per90_mean
    if _has_base(df, "Aerial duels per 90") and _has_base(df, "Aerial duels won, %"):
        A = _slot_matrix(df, "Aerial duels per 90")
        B = _slot_matrix(df, "Aerial duels won, %")
        prod = np.where(~np.isnan(A) & ~np.isnan(B), A * B / 100.0, np.nan)
        result["aerial_duels_won_per90_mean"] = _row_mean(prod)
    else:
        result["aerial_duels_won_per90_mean"] = np.full(n, np.nan)

    # 8. non_penalty_goals_cv
    if _has_base(df, "Non-penalty goals per 90"):
        M = _slot_matrix(df, "Non-penalty goals per 90")
        valid = ~np.isnan(M)
        cnt = valid.sum(axis=1)
        mean = _row_mean(M)
        dev = np.where(valid, M - np.where(np.isnan(mean), 0.0, mean)[:, None], 0.0)
        var = (dev ** 2).sum(axis=1) / np.where(cnt >= 2, cnt - 1, 1)
        sd = np.sqrt(var)
        ok = (cnt >= 2) & (mean > 0)
        safe_mean = np.where(ok, mean, 1.0)
        cv = np.where(ok, sd / safe_mean, np.nan)
        result["non_penalty_goals_cv"] = cv
    else:
        result["non_penalty_goals_cv"] = np.full(n, np.nan)

    # 9. tier_step_adjusted_xg_output
    xg1 = _single_col(df, "xG per 90_s1")
    xa1 = _single_col(df, "xA per 90_s1")
    tier_s1 = _single_col(df, "tier_s1")
    tier_d = _single_col(df, "tier_d")
    ok = ~np.isnan(xg1) & ~np.isnan(xa1) & ~np.isnan(tier_s1) & ~np.isnan(tier_d) & (tier_d != 0)
    safe_tier_d = np.where(ok, tier_d, 1.0)
    result["tier_step_adjusted_xg_output"] = np.where(
        ok, (xg1 + xa1) * (tier_s1 / safe_tier_d), np.nan
    )

    # 10. completed_box_passes_per90_mean
    if _has_base(df, "Passes to penalty area per 90") and _has_base(df, "Accurate passes to penalty area, %"):
        A = _slot_matrix(df, "Passes to penalty area per 90")
        B = _slot_matrix(df, "Accurate passes to penalty area, %")
        prod = np.where(~np.isnan(A) & ~np.isnan(B), A * B / 100.0, np.nan)
        result["completed_box_passes_per90_mean"] = _row_mean(prod)
    else:
        result["completed_box_passes_per90_mean"] = np.full(n, np.nan)

    # 11. successful_dribbles_per90_mean
    if _has_base(df, "Dribbles per 90") and _has_base(df, "Successful dribbles, %"):
        A = _slot_matrix(df, "Dribbles per 90")
        B = _slot_matrix(df, "Successful dribbles, %")
        prod = np.where(~np.isnan(A) & ~np.isnan(B), A * B / 100.0, np.nan)
        result["successful_dribbles_per90_mean"] = _row_mean(prod)
    else:
        result["successful_dribbles_per90_mean"] = np.full(n, np.nan)

    out = pd.DataFrame(
        {k: _clean(v) for k, v in result.items()},
        index=df.index,
    )
    return out


def derive_features(df):
    return _create_derived_features(df)