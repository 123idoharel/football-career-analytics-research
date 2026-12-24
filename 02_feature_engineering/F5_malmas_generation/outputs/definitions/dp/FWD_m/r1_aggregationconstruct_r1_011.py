def _slot_matrix(df, template, slots=(1, 2, 3, 4, 5)):
    cols = []
    for k in slots:
        s = pd.to_numeric(df[template.format(k)], errors="coerce")
        cols.append(s.to_numpy(dtype=float))
    return np.column_stack(cols)


def _columns_exist(df, cols):
    return all(c in df.columns for c in cols)


def _mean_of_products_over_observed(df, p_tpl, w_tpl):
    P = _slot_matrix(df, p_tpl)
    W = _slot_matrix(df, w_tpl)
    valid = ~np.isnan(P) & ~np.isnan(W)
    prod = np.where(valid, P * W / 100.0, 0.0)
    cnt = valid.sum(axis=1)
    total = prod.sum(axis=1)
    mean = total / np.maximum(cnt, 1)
    return np.where(cnt > 0, mean, np.nan)


def _feat_offensive_duel_wins_per90_mean(df):
    return _mean_of_products_over_observed(
        df, "Offensive duels per 90_s{}", "Offensive duels won, %_s{}"
    )


def _feat_completed_box_passes_per90_s1(df):
    p = pd.to_numeric(df["Passes to penalty area per 90_s1"], errors="coerce").to_numpy(dtype=float)
    w = pd.to_numeric(df["Accurate passes to penalty area, %_s1"], errors="coerce").to_numpy(dtype=float)
    return p * w / 100.0


def _feat_head_goal_share_career(df):
    H = _slot_matrix(df, "Head goals per 90_s{}")
    G = _slot_matrix(df, "Goals per 90_s{}")
    valid = ~np.isnan(H) & ~np.isnan(G)
    cnt = valid.sum(axis=1)
    sum_h = np.where(valid, H, 0.0).sum(axis=1)
    sum_g = np.where(valid, G, 0.0).sum(axis=1)
    safe_g = np.where(sum_g == 0, 1.0, sum_g)
    share = sum_h / safe_g
    return np.where((cnt > 0) & (sum_g != 0), share, np.nan)


def _feat_assist_minus_xa_gap_mean(df):
    A = _slot_matrix(df, "Assists per 90_s{}")
    X = _slot_matrix(df, "xA per 90_s{}")
    valid = ~np.isnan(A) & ~np.isnan(X)
    diff = np.where(valid, A - X, 0.0)
    cnt = valid.sum(axis=1)
    mean = diff.sum(axis=1) / np.maximum(cnt, 1)
    return np.where(cnt > 0, mean, np.nan)


def _feat_goals_per90_recent_vs_history(df):
    G = _slot_matrix(df, "Goals per 90_s{}")
    g1 = G[:, 0]
    older = G[:, 1:]
    valid = ~np.isnan(older)
    cnt = valid.sum(axis=1)
    hist_sum = np.where(valid, older, 0.0).sum(axis=1)
    hist_mean = hist_sum / np.maximum(cnt, 1)
    ok = ~np.isnan(g1) & (cnt > 0)
    return np.where(ok, g1 - hist_mean, np.nan)


def _feat_minutes_trend_slope(df):
    M = _slot_matrix(df, "minutes_s{}")
    t_all = -np.arange(1, 6, dtype=float)
    n = M.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _feat_successful_dribbles_per90_mean(df):
    return _mean_of_products_over_observed(
        df, "Dribbles per 90_s{}", "Successful dribbles, %_s{}"
    )


def _feat_shot_accuracy_dispersion(df):
    S = _slot_matrix(df, "Shots on target, %_s{}")
    valid = ~np.isnan(S)
    cnt = valid.sum(axis=1)
    cnt_safe = np.maximum(cnt, 1)
    mean = np.where(valid, S, 0.0).sum(axis=1) / cnt_safe
    dev = np.where(valid, S - mean[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / cnt_safe
    return np.where(cnt >= 2, np.sqrt(var), np.nan)


def build_derived_features(df):
    n = len(df)
    nan_col = np.full(n, np.nan)

    specs = [
        (
            "offensive_duel_wins_per90_mean",
            [f"Offensive duels per 90_s{k}" for k in range(1, 6)]
            + [f"Offensive duels won, %_s{k}" for k in range(1, 6)],
            _feat_offensive_duel_wins_per90_mean,
        ),
        (
            "completed_box_passes_per90_s1",
            ["Passes to penalty area per 90_s1", "Accurate passes to penalty area, %_s1"],
            _feat_completed_box_passes_per90_s1,
        ),
        (
            "head_goal_share_career",
            [f"Head goals per 90_s{k}" for k in range(1, 6)]
            + [f"Goals per 90_s{k}" for k in range(1, 6)],
            _feat_head_goal_share_career,
        ),
        (
            "assist_minus_xa_gap_mean",
            [f"Assists per 90_s{k}" for k in range(1, 6)]
            + [f"xA per 90_s{k}" for k in range(1, 6)],
            _feat_assist_minus_xa_gap_mean,
        ),
        (
            "goals_per90_recent_vs_history",
            [f"Goals per 90_s{k}" for k in range(1, 6)],
            _feat_goals_per90_recent_vs_history,
        ),
        (
            "minutes_trend_slope",
            [f"minutes_s{k}" for k in range(1, 6)],
            _feat_minutes_trend_slope,
        ),
        (
            "successful_dribbles_per90_mean",
            [f"Dribbles per 90_s{k}" for k in range(1, 6)]
            + [f"Successful dribbles, %_s{k}" for k in range(1, 6)],
            _feat_successful_dribbles_per90_mean,
        ),
        (
            "shot_accuracy_dispersion",
            [f"Shots on target, %_s{k}" for k in range(1, 6)],
            _feat_shot_accuracy_dispersion,
        ),
    ]

    out = {}
    for name, required, fn in specs:
        if _columns_exist(df, required) and n > 0:
            values = np.asarray(fn(df), dtype=float)
        else:
            values = nan_col.copy()
        out[name] = values

    return pd.DataFrame(out, index=df.index)