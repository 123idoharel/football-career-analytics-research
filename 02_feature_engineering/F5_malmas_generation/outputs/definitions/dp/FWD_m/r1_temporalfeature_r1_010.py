def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _slot_matrix(df, template):
    cols = []
    for k in range(1, 6):
        col = template.format(k)
        cols.append(pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float))
    return np.column_stack(cols)


def _masked_mean(M):
    cnt = (~np.isnan(M)).sum(axis=1)
    total = np.nansum(M, axis=1)
    mean = np.where(cnt > 0, total / np.maximum(cnt, 1), np.nan)
    return mean, cnt


def _row_slope(M, min_obs=2):
    n = M.shape[0]
    out = np.full(n, np.nan)
    t_all = -np.arange(1, 6, dtype=float)
    for i in range(n):
        row = M[i]
        mask = ~np.isnan(row)
        if mask.sum() >= min_obs:
            out[i] = np.polyfit(t_all[mask], row[mask], 1)[0]
    return out


def _recent_gap_vs_career(M):
    r = M[:, 0]
    m, cnt_old = _masked_mean(M[:, 1:])
    valid = (~np.isnan(r)) & (cnt_old > 0)
    return np.where(valid, r - m, np.nan)


def derive_forward_trajectory_features(df):
    n = len(df)
    idx = df.index
    out = {}

    def nan_col():
        return np.full(n, np.nan)

    # 1. xa_per90_trend_slope
    cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        out["xa_per90_trend_slope"] = _row_slope(_slot_matrix(df, "xA per 90_s{}"), 2)
    else:
        out["xa_per90_trend_slope"] = nan_col()

    # 2. box_touch_recent_gap_vs_career
    cols = [f"Touches in box per 90_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        M = _slot_matrix(df, "Touches in box per 90_s{}")
        out["box_touch_recent_gap_vs_career"] = _recent_gap_vs_career(M)
    else:
        out["box_touch_recent_gap_vs_career"] = nan_col()

    # 3. creation_share_of_expected_output
    cols = [f"xA per 90_s{k}" for k in range(1, 6)] + [f"xG per 90_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        MA = _slot_matrix(df, "xA per 90_s{}")
        MG = _slot_matrix(df, "xG per 90_s{}")
        A, _ = _masked_mean(MA)
        G, _ = _masked_mean(MG)
        denom = A + G
        valid = (~np.isnan(denom)) & (denom > 0)
        safe = np.where(valid, denom, 1.0)
        out["creation_share_of_expected_output"] = np.where(valid, A / safe, np.nan)
    else:
        out["creation_share_of_expected_output"] = nan_col()

    # 4. minutes_workload_cv
    cols = [f"minutes_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        M = _slot_matrix(df, "minutes_s{}")
        m, cnt = _masked_mean(M)
        dev = M - m[:, None]
        var = np.nansum(dev ** 2, axis=1) / np.maximum(cnt, 1)
        sd = np.sqrt(var)
        valid = (cnt >= 2) & (~np.isnan(m)) & (m > 0)
        safe_m = np.where(valid, m, 1.0)
        out["minutes_workload_cv"] = np.where(valid, sd / safe_m, np.nan)
    else:
        out["minutes_workload_cv"] = nan_col()

    # 5. league_tier_career_slope
    cols = [f"tier_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        out["league_tier_career_slope"] = _row_slope(_slot_matrix(df, "tier_s{}"), 2)
    else:
        out["league_tier_career_slope"] = nan_col()

    # 6. offensive_duel_wins_volume_weighted
    cols = []
    for k in range(1, 6):
        cols.append(f"Offensive duels per 90_s{k}")
        cols.append(f"Offensive duels won, %_s{k}")
    if _has_columns(df, cols):
        D = _slot_matrix(df, "Offensive duels per 90_s{}")
        P = _slot_matrix(df, "Offensive duels won, %_s{}")
        both = (~np.isnan(D)) & (~np.isnan(P))
        wins = np.where(both, D * P / 100.0, 0.0)
        vol = np.where(both, D, 0.0)
        num = wins.sum(axis=1)
        den = vol.sum(axis=1)
        n_obs = both.sum(axis=1)
        valid = (n_obs > 0) & (den > 0)
        safe_den = np.where(valid, den, 1.0)
        out["offensive_duel_wins_volume_weighted"] = np.where(valid, num / safe_den, np.nan)
    else:
        out["offensive_duel_wins_volume_weighted"] = nan_col()

    # 7. progressive_runs_trend_slope
    cols = [f"Progressive runs per 90_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        out["progressive_runs_trend_slope"] = _row_slope(
            _slot_matrix(df, "Progressive runs per 90_s{}"), 2
        )
    else:
        out["progressive_runs_trend_slope"] = nan_col()

    # 8. shot_accuracy_recent_gap_vs_career
    cols = [f"Shots on target, %_s{k}" for k in range(1, 6)]
    if _has_columns(df, cols):
        M = _slot_matrix(df, "Shots on target, %_s{}")
        out["shot_accuracy_recent_gap_vs_career"] = _recent_gap_vs_career(M)
    else:
        out["shot_accuracy_recent_gap_vs_career"] = nan_col()

    # 9. shot_volume_weighted_conversion
    cols = []
    for k in range(1, 6):
        cols.append(f"Shots per 90_s{k}")
        cols.append(f"Goal conversion, %_s{k}")
    if _has_columns(df, cols):
        S = _slot_matrix(df, "Shots per 90_s{}")
        C = _slot_matrix(df, "Goal conversion, %_s{}")
        both = (~np.isnan(S)) & (~np.isnan(C))
        goals = np.where(both, S * C / 100.0, 0.0)
        vol = np.where(both, S, 0.0)
        num = goals.sum(axis=1)
        den = vol.sum(axis=1)
        n_obs = both.sum(axis=1)
        valid = (n_obs > 0) & (den > 0)
        safe_den = np.where(valid, den, 1.0)
        out["shot_volume_weighted_conversion"] = np.where(valid, num / safe_den, np.nan)
    else:
        out["shot_volume_weighted_conversion"] = nan_col()

    return pd.DataFrame(out, index=idx)