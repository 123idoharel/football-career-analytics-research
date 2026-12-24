def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: {col}")
    return pd.to_numeric(df[col], errors="coerce")


def _check_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base columns: {missing}")


def _observed_mean(frame):
    return frame.mean(axis=1, skipna=True)


def _observed_slopes(values_matrix, t_values):
    # values_matrix: 2D numpy array (rows x slots), NaN for missing
    n_rows, n_slots = values_matrix.shape
    slopes = np.full(n_rows, np.nan)
    t = np.asarray(t_values, dtype=float)
    for i in range(n_rows):
        y = values_matrix[i]
        mask = ~np.isnan(y)
        if mask.sum() < 2:
            continue
        tt = t[mask]
        yy = y[mask]
        t_mean = tt.mean()
        denom = ((tt - t_mean) ** 2).sum()
        if denom == 0:
            continue
        slopes[i] = (((tt - t_mean) * (yy - yy.mean())).sum()) / denom
    return slopes


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. tier_step_change_on_move
    _check_columns(df, ["tier_d", "tier_s1"])
    tier_d = _safe_col(df, "tier_d")
    tier_s1 = _safe_col(df, "tier_s1")
    out["tier_step_change_on_move"] = tier_d - tier_s1

    # 2. finishing_overperformance_mean
    goal_cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    _check_columns(df, goal_cols + xg_cols)
    diffs = []
    for k in range(1, 6):
        g = _safe_col(df, f"Goals per 90_s{k}")
        x = _safe_col(df, f"xG per 90_s{k}")
        d = g - x
        d[g.isna() | x.isna()] = np.nan
        diffs.append(d)
    diff_df = pd.concat(diffs, axis=1)
    out["finishing_overperformance_mean"] = diff_df.mean(axis=1, skipna=True)

    # 3. dribble_success_trend_slope
    drib_cols = [f"Successful dribbles, %_s{k}" for k in range(1, 6)]
    _check_columns(df, drib_cols)
    drib_matrix = np.column_stack(
        [_safe_col(df, f"Successful dribbles, %_s{k}").to_numpy(dtype=float) for k in range(1, 6)]
    )
    # slot k=1 -> t=-1, k=2 -> t=-2, ...
    t_vals = [-k for k in range(1, 6)]
    out["dribble_success_trend_slope"] = _observed_slopes(drib_matrix, t_vals)

    # 4. xg_per_shot_s1
    _check_columns(df, ["xG per 90_s1", "Shots per 90_s1"])
    xg1 = _safe_col(df, "xG per 90_s1")
    sh1 = _safe_col(df, "Shots per 90_s1")
    ratio = xg1 / sh1
    ratio[sh1.isna() | (sh1 == 0)] = np.nan
    out["xg_per_shot_s1"] = ratio.replace([np.inf, -np.inf], np.nan)

    # 5. non_penalty_goal_scoring_cv
    npg_cols = [f"Non-penalty goals per 90_s{k}" for k in range(1, 6)]
    _check_columns(df, npg_cols)
    npg_df = pd.concat([_safe_col(df, c) for c in npg_cols], axis=1)
    npg_mean = npg_df.mean(axis=1, skipna=True)
    npg_std = npg_df.std(axis=1, skipna=True, ddof=1)
    n_obs = npg_df.notna().sum(axis=1)
    cv = npg_std / npg_mean
    cv[(n_obs < 2) | (npg_mean == 0)] = np.nan
    out["non_penalty_goal_scoring_cv"] = cv.replace([np.inf, -np.inf], np.nan)

    # 6. goals_per_box_touch_s1
    _check_columns(df, ["Goals per 90_s1", "Touches in box per 90_s1"])
    g1 = _safe_col(df, "Goals per 90_s1")
    tb1 = _safe_col(df, "Touches in box per 90_s1")
    gbt = g1 / tb1
    gbt[tb1.isna() | (tb1 == 0)] = np.nan
    out["goals_per_box_touch_s1"] = gbt.replace([np.inf, -np.inf], np.nan)

    # 7. xg_trajectory_recent_vs_history
    _check_columns(df, xg_cols)
    xg_s1 = _safe_col(df, "xG per 90_s1")
    xg_hist = pd.concat([_safe_col(df, f"xG per 90_s{k}") for k in range(2, 6)], axis=1)
    hist_mean = xg_hist.mean(axis=1, skipna=True)
    hist_n = xg_hist.notna().sum(axis=1)
    traj = xg_s1 - hist_mean
    traj[xg_s1.isna() | (hist_n == 0)] = np.nan
    out["xg_trajectory_recent_vs_history"] = traj

    # 8. mean_injury_days_out_observed
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    _check_columns(df, inj_cols)
    inj_df = pd.concat([_safe_col(df, c) for c in inj_cols], axis=1)
    out["mean_injury_days_out_observed"] = inj_df.mean(axis=1, skipna=True)

    # 9. aerial_won_volume_mean
    aer_cols = []
    for k in range(1, 6):
        aer_cols.append(f"Aerial duels per 90_s{k}")
        aer_cols.append(f"Aerial duels won, %_s{k}")
    _check_columns(df, aer_cols)
    won_parts = []
    for k in range(1, 6):
        per90 = _safe_col(df, f"Aerial duels per 90_s{k}")
        pct = _safe_col(df, f"Aerial duels won, %_s{k}")
        won = per90 * pct / 100.0
        won[per90.isna() | pct.isna()] = np.nan
        won_parts.append(won)
    won_df = pd.concat(won_parts, axis=1)
    out["aerial_won_volume_mean"] = won_df.mean(axis=1, skipna=True)

    # 10. club_tier_step_change_on_move
    _check_columns(df, ["club_tier_d", "club_tier_s1"])
    ct_d = _safe_col(df, "club_tier_d")
    ct_s1 = _safe_col(df, "club_tier_s1")
    out["club_tier_step_change_on_move"] = ct_d - ct_s1

    return out[[
        "tier_step_change_on_move",
        "finishing_overperformance_mean",
        "dribble_success_trend_slope",
        "xg_per_shot_s1",
        "non_penalty_goal_scoring_cv",
        "goals_per_box_touch_s1",
        "xg_trajectory_recent_vs_history",
        "mean_injury_days_out_observed",
        "aerial_won_volume_mean",
        "club_tier_step_change_on_move",
    ]]