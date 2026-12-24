def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_div(numerator, denominator):
    denominator = pd.Series(denominator).astype(float)
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def _row_slope(matrix_values, x_positions):
    # matrix_values: (n_rows, k) array with NaN for unobserved slots
    # x_positions: (k,) array of time coordinates
    y = matrix_values
    mask = ~np.isnan(y)
    n_obs = mask.sum(axis=1)
    y_zero = np.where(mask, y, 0.0)
    x_b = np.broadcast_to(x_positions, y.shape)
    x_zero = np.where(mask, x_b, 0.0)

    safe_n = np.where(n_obs > 0, n_obs, 1)
    mean_x = x_zero.sum(axis=1) / safe_n
    mean_y = y_zero.sum(axis=1) / safe_n

    dx = np.where(mask, x_b - mean_x[:, None], 0.0)
    dy = np.where(mask, y - mean_y[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)

    valid = (n_obs >= 2) & (var > 0)
    safe_var = np.where(valid, var, 1.0)
    slope = np.where(valid, cov / safe_var, np.nan)
    return slope


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. successful_progressive_passes_per90_s1
    prog = _get_numeric(df, "Progressive passes per 90_s1")
    prog_acc = _get_numeric(df, "Accurate progressive passes, %_s1")
    out["successful_progressive_passes_per90_s1"] = prog * prog_acc / 100.0

    # 2. finishing_over_xG_per_shot_s1
    goals = _get_numeric(df, "Goals per 90_s1")
    xg = _get_numeric(df, "xG per 90_s1")
    shots = _get_numeric(df, "Shots per 90_s1")
    out["finishing_over_xG_per_shot_s1"] = _safe_div(goals - xg, shots)

    # 3. xA_per_key_pass_s1
    xa1 = _get_numeric(df, "xA per 90_s1")
    key_passes = _get_numeric(df, "Key passes per 90_s1")
    out["xA_per_key_pass_s1"] = _safe_div(xa1, key_passes)

    # 4. xA_per90_trend_slope (season index: s1 most recent, so time = -k)
    xa_cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    xa_matrix = np.column_stack([_get_numeric(df, c).values for c in xa_cols])
    time_positions = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    out["xA_per90_trend_slope"] = _row_slope(xa_matrix, time_positions)

    # 5. defensive_duel_consistency_cv
    dd_cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    dd_frame = pd.DataFrame({c: _get_numeric(df, c) for c in dd_cols}, index=df.index)
    dd_count = dd_frame.count(axis=1)
    dd_mean = dd_frame.mean(axis=1)
    dd_std = dd_frame.std(axis=1, ddof=1)
    dd_cv = _safe_div(dd_std, dd_mean)
    out["defensive_duel_consistency_cv"] = dd_cv.where(dd_count >= 2)

    # 6. pass_volume_weighted_accuracy_change_s1_s2
    acc1 = _get_numeric(df, "Accurate passes, %_s1")
    pv1 = _get_numeric(df, "Passes per 90_s1")
    acc2 = _get_numeric(df, "Accurate passes, %_s2")
    pv2 = _get_numeric(df, "Passes per 90_s2")
    numer = acc1 * pv1 - acc2 * pv2
    denom = pv1 + pv2
    out["pass_volume_weighted_accuracy_change_s1_s2"] = _safe_div(numer, denom)

    # 7. valuation_growth_with_tier_move
    mv_start = _get_numeric(df, "mv_start_eur_s1")
    mv_end = _get_numeric(df, "mv_end_eur_s1")
    tier1 = _get_numeric(df, "tier_s1")
    tier2 = _get_numeric(df, "tier_s2")
    growth = _safe_div(mv_end, mv_start) - 1.0
    tier_sign = pd.Series(np.sign(tier2 - tier1), index=df.index, dtype=float)
    out["valuation_growth_with_tier_move"] = growth * tier_sign

    # 8. injury_days_per_match_played_s1
    inj_days = _get_numeric(df, "inj_days_out_s1")
    matches = _get_numeric(df, "matches_s1")
    out["injury_days_per_match_played_s1"] = _safe_div(inj_days, matches)

    # 9. fouls_drawn_per_successful_dribble_s1
    dribbles = _get_numeric(df, "Dribbles per 90_s1")
    succ_drib_pct = _get_numeric(df, "Successful dribbles, %_s1")
    fouls = _get_numeric(df, "Fouls suffered per 90_s1")
    successful_dribbles = dribbles * succ_drib_pct / 100.0
    out["fouls_drawn_per_successful_dribble_s1"] = _safe_div(fouls, successful_dribbles)

    # 10. two_way_contribution_balance_s1_s2
    att1 = _get_numeric(df, "Successful attacking actions per 90_s1")
    def1 = _get_numeric(df, "Successful defensive actions per 90_s1")
    att2 = _get_numeric(df, "Successful attacking actions per 90_s2")
    def2 = _get_numeric(df, "Successful defensive actions per 90_s2")
    bal1 = _safe_div(att1 - def1, att1 + def1)
    bal2 = _safe_div(att2 - def2, att2 + def2)
    out["two_way_contribution_balance_s1_s2"] = pd.concat(
        [bal1, bal2], axis=1
    ).mean(axis=1, skipna=True)

    return out