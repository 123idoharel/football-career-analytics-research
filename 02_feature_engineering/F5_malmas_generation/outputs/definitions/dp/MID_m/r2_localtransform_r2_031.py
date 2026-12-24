def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_slot_frame(df, base_name, slots):
    cols = {}
    for k in slots:
        cname = f"{base_name}_s{k}"
        cols[k] = _get_numeric(df, cname)
    return pd.DataFrame(cols, index=df.index)


def _safe_ratio(numer, denom):
    denom = denom.replace(0, np.nan)
    return numer / denom


def _ols_slope_over_slots(y_frame, slots):
    t_vals = np.array([-float(k) for k in slots])
    y = y_frame[list(slots)].to_numpy(dtype=float)
    mask = ~np.isnan(y)
    y0 = np.where(mask, y, 0.0)
    n = mask.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)

    mt = (mask * t_vals).sum(axis=1) / n_safe
    my = y0.sum(axis=1) / n_safe

    dt = t_vals[np.newaxis, :] - mt[:, np.newaxis]
    dy = y0 - my[:, np.newaxis]

    cov = (mask * dt * dy).sum(axis=1)
    var = (mask * dt * dt).sum(axis=1)

    valid = (n >= 2) & (var > 0)
    var_safe = np.where(var > 0, var, 1.0)
    slope = np.where(valid, cov / var_safe, np.nan)
    return pd.Series(slope, index=y_frame.index, dtype=float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Club tier move delta
    club_d = _get_numeric(df, "club_tier_d")
    club_s1 = _get_numeric(df, "club_tier_s1")
    out["club_tier_move_delta"] = club_d - club_s1

    # 2. Touches in box per 90 trend slope (t = -k, k = 1..5)
    touches = _get_slot_frame(df, "Touches in box per 90", range(1, 6))
    out["touches_in_box_per90_trend_slope"] = _ols_slope_over_slots(touches, list(range(1, 6)))

    # 3. Vertical pass share (s1)
    vert_s1 = _get_numeric(df, "Vertical passes per 90_s1")
    passes_s1 = _get_numeric(df, "Passes per 90_s1")
    out["vertical_pass_share_s1"] = _safe_ratio(vert_s1, passes_s1)

    # 4. Penalty area entry share (s1)
    pen_s1 = _get_numeric(df, "Passes to penalty area per 90_s1")
    third_s1 = _get_numeric(df, "Passes to final third per 90_s1")
    out["penalty_area_entry_share_s1"] = _safe_ratio(pen_s1, third_s1)

    # 5. Goals minus xG per 90, history mean over slots where both observed
    goals = _get_slot_frame(df, "Goals per 90", range(1, 6))
    xg = _get_slot_frame(df, "xG per 90", range(1, 6))
    goal_minus_xg = goals - xg
    out["goals_minus_xg_per90_history_mean"] = goal_minus_xg.mean(axis=1, skipna=True)

    # 6. Progressive carry to pass ratio (s1)
    prog_runs_s1 = _get_numeric(df, "Progressive runs per 90_s1")
    prog_pass_s1 = _get_numeric(df, "Progressive passes per 90_s1")
    out["progressive_carry_to_pass_ratio_s1"] = _safe_ratio(prog_runs_s1, prog_pass_s1)

    # 7. xA per shot assist (s1)
    xa_s1 = _get_numeric(df, "xA per 90_s1")
    sa_s1 = _get_numeric(df, "Shot assists per 90_s1")
    out["xa_per_shot_assist_s1"] = _safe_ratio(xa_s1, sa_s1)

    # 8. Passes per 90 recent z-score vs own history
    passes_hist = _get_slot_frame(df, "Passes per 90", range(1, 6))
    hist_mean = passes_hist.mean(axis=1, skipna=True)
    hist_std = passes_hist.std(axis=1, ddof=1, skipna=True)
    hist_std = hist_std.replace(0, np.nan)
    out["passes_per90_recent_zscore_history"] = (passes_hist[1] - hist_mean) / hist_std

    # 9. Accurate final-third passes per 90 history mean
    ft_hist = _get_slot_frame(df, "Passes to final third per 90", range(1, 6))
    ft_acc = _get_slot_frame(df, "Accurate passes to final third, %", range(1, 6))
    completed = ft_hist * ft_acc / 100.0
    out["accurate_final_third_passes_per90_history_mean"] = completed.mean(axis=1, skipna=True)

    # 10. Pass length recent vs history gap (s1 minus mean of s2..s5)
    pl = _get_slot_frame(df, "Average pass length, m", range(1, 6))
    older_mean = pl[[2, 3, 4, 5]].mean(axis=1, skipna=True)
    out["pass_length_recent_vs_history_gap"] = pl[1] - older_mean

    return out