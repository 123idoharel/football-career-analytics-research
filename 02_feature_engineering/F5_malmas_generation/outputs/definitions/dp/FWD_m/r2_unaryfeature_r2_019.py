def _norm(s):
    return "".join(str(s).lower().split())


def _column_index(df):
    idx = {}
    for c in df.columns:
        idx.setdefault(_norm(c), c)
    return idx


def _resolve_slots(df, base):
    idx = _column_index(df)
    out = []
    nb = _norm(base)
    for k in range(1, 6):
        out.append(idx.get(f"{nb}_s{k}"))
    return out


def _resolve_single(df, name):
    idx = _column_index(df)
    return idx.get(_norm(name))


def _slot_matrix(df, base):
    n = len(df)
    cols = []
    for actual in _resolve_slots(df, base):
        if actual is not None:
            cols.append(pd.to_numeric(df[actual], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(n, np.nan))
    return np.column_stack(cols)


def _has_slots(df, base):
    return any(c is not None for c in _resolve_slots(df, base))


def _single_col(df, name):
    actual = _resolve_single(df, name)
    if actual is not None:
        return pd.to_numeric(df[actual], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _row_mean(M):
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    denom = np.where(cnt > 0, cnt, 1)
    return np.where(cnt > 0, total / denom, np.nan)


def _row_slope(M):
    t_all = -np.arange(1, 6, dtype=float)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _product_mean(df, base_a, base_b):
    if not (_has_slots(df, base_a) and _has_slots(df, base_b)):
        return np.full(len(df), np.nan)
    A = _slot_matrix(df, base_a)
    B = _slot_matrix(df, base_b)
    prod = np.where(~np.isnan(A) & ~np.isnan(B), A * B / 100.0, np.nan)
    return _row_mean(prod)


def _clean(arr):
    arr = np.asarray(arr, dtype=float).copy()
    arr[~np.isfinite(arr)] = np.nan
    return arr


def _create_derived_features(df):
    n = len(df)
    result = {}

    result["progressive_passes_quality_weighted_mean"] = _product_mean(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )

    if _has_slots(df, "xG per 90"):
        M = _slot_matrix(df, "xG per 90")
        result["xg90_recent_minus_history_mean"] = M[:, 0] - _row_mean(M[:, 1:])
        result["xg90_trend_slope_recency_obs"] = _row_slope(M)
    else:
        result["xg90_recent_minus_history_mean"] = np.full(n, np.nan)
        result["xg90_trend_slope_recency_obs"] = np.full(n, np.nan)

    if _has_slots(df, "Offensive duels won, %"):
        result["offensive_duel_win_trend_slope"] = _row_slope(
            _slot_matrix(df, "Offensive duels won, %")
        )
    else:
        result["offensive_duel_win_trend_slope"] = np.full(n, np.nan)

    if _has_slots(df, "Goals per 90") and _has_slots(df, "Shots per 90"):
        G = _slot_matrix(df, "Goals per 90")
        S = _slot_matrix(df, "Shots per 90")
        valid = ~np.isnan(G) & ~np.isnan(S) & (S > 0)
        safe_S = np.where(valid, S, 1.0)
        ratio = np.where(valid, G / safe_S, np.nan)
        result["shot_to_goal_efficiency_mean"] = _row_mean(ratio)
    else:
        result["shot_to_goal_efficiency_mean"] = np.full(n, np.nan)

    if _has_slots(df, "Touches in box per 90"):
        result["box_touch_trend_slope"] = _row_slope(
            _slot_matrix(df, "Touches in box per 90")
        )
    else:
        result["box_touch_trend_slope"] = np.full(n, np.nan)

    result["aerial_duels_won_per90_mean"] = _product_mean(
        df, "Aerial duels per 90", "Aerial duels won, %"
    )

    if _has_slots(df, "Non-penalty goals per 90"):
        M = _slot_matrix(df, "Non-penalty goals per 90")
        valid = ~np.isnan(M)
        cnt = valid.sum(axis=1)
        mean = _row_mean(M)
        centered = np.where(valid, M - np.where(np.isnan(mean), 0.0, mean)[:, None], 0.0)
        var = (centered ** 2).sum(axis=1) / np.where(cnt >= 2, cnt - 1, 1)
        sd = np.sqrt(var)
        ok = (cnt >= 2) & (mean > 0)
        safe_mean = np.where(ok, mean, 1.0)
        result["non_penalty_goals_cv"] = np.where(ok, sd / safe_mean, np.nan)
    else:
        result["non_penalty_goals_cv"] = np.full(n, np.nan)

    xg1 = _single_col(df, "xG per 90_s1")
    xa1 = _single_col(df, "xA per 90_s1")
    tier_s1 = _single_col(df, "tier_s1")
    tier_d = _single_col(df, "tier_d")
    ok = ~np.isnan(xg1) & ~np.isnan(xa1) & ~np.isnan(tier_s1) & ~np.isnan(tier_d) & (tier_d != 0)
    safe_tier_d = np.where(ok, tier_d, 1.0)
    result["tier_step_adjusted_xg_output"] = np.where(
        ok, (xg1 + xa1) * (tier_s1 / safe_tier_d), np.nan
    )

    result["completed_box_passes_per90_mean"] = _product_mean(
        df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
    )

    result["successful_dribbles_per90_mean"] = _product_mean(
        df, "Dribbles per 90", "Successful dribbles, %"
    )

    return pd.DataFrame(
        {k: _clean(v) for k, v in result.items()},
        index=df.index,
    )


def derive_features(df):
    return _create_derived_features(df)