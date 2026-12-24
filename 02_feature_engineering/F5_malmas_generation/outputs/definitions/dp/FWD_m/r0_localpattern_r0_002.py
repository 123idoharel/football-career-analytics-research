def _get_numeric_col(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_col(df, metric, k):
    return _get_numeric_col(df, f"{metric}_s{k}")


def _row_slope(matrix, t_values):
    n_rows = matrix.shape[0]
    out = np.full(n_rows, np.nan, dtype=float)
    for i in range(n_rows):
        row = matrix[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            try:
                out[i] = np.polyfit(t_values[mask], row[mask], 1)[0]
            except (np.linalg.LinAlgError, ValueError):
                out[i] = np.nan
    return out


def _derive_features(df):
    max_slot = 5
    slots = list(range(1, max_slot + 1))
    t_values = np.array([-k for k in slots], dtype=float)
    idx = df.index
    result = pd.DataFrame(index=idx)

    # 1. finishing_overperformance_mean_obs
    ratio_cols = []
    for k in slots:
        g = _slot_col(df, "Goals per 90", k)
        x = _slot_col(df, "xG per 90", k)
        valid = g.notna() & x.notna() & (x > 0)
        x_safe = np.where(valid, x.values, 1.0)
        ratio = np.where(valid, g.values / x_safe, np.nan)
        ratio_cols.append(ratio)
    ratio_df = pd.DataFrame(np.column_stack(ratio_cols), index=idx)
    result["finishing_overperformance_mean_obs"] = ratio_df.mean(axis=1, skipna=True)

    # 2. tier_move_delta_vs_s1
    tier_d = _get_numeric_col(df, "tier_d")
    tier_s1 = _get_numeric_col(df, "tier_s1")
    result["tier_move_delta_vs_s1"] = tier_d - tier_s1

    # 3. xG_per_90_trend_slope_obs
    xg_matrix = np.column_stack([_slot_col(df, "xG per 90", k).values for k in slots])
    result["xG_per_90_trend_slope_obs"] = _row_slope(xg_matrix, t_values)

    # 4. shot_quality_xG_per_shot_s1
    xg1 = _slot_col(df, "xG per 90", 1)
    shots1 = _slot_col(df, "Shots per 90", 1)
    shot_valid = shots1.notna() & (shots1 > 0) & xg1.notna()
    shots_safe = np.where(shot_valid, shots1.values, 1.0)
    result["shot_quality_xG_per_shot_s1"] = np.where(
        shot_valid, xg1.values / shots_safe, np.nan
    )

    # 5. goals_per_90_volatility_obs
    goal_matrix = pd.DataFrame(
        np.column_stack([_slot_col(df, "Goals per 90", k).values for k in slots]),
        index=idx,
    )
    obs_count = goal_matrix.notna().sum(axis=1)
    goal_std = goal_matrix.std(axis=1, ddof=0, skipna=True)
    result["goals_per_90_volatility_obs"] = goal_std.where(obs_count >= 2, np.nan)

    # 6. shots_peak_decline_obs
    shots_matrix = pd.DataFrame(
        np.column_stack([_slot_col(df, "Shots per 90", k).values for k in slots]),
        index=idx,
    )
    shots_peak = shots_matrix.max(axis=1, skipna=True)
    result["shots_peak_decline_obs"] = (shots_peak - shots1).where(shots1.notna(), np.nan)

    # 7. injury_burden_share_obs
    inj_matrix = pd.DataFrame(
        np.column_stack([_slot_col(df, "inj_days_out", k).values for k in slots]),
        index=idx,
    )
    inj_observed = inj_matrix.notna().sum(axis=1)
    inj_positive = (inj_matrix > 0).sum(axis=1)
    inj_observed_safe = inj_observed.where(inj_observed > 0, np.nan)
    result["injury_burden_share_obs"] = inj_positive / inj_observed_safe

    # 8. minutes_per_match_trend_obs
    mpm_cols = []
    for k in slots:
        minutes = _slot_col(df, "minutes", k)
        matches = _slot_col(df, "matches", k)
        valid = minutes.notna() & matches.notna() & (matches > 0)
        matches_safe = np.where(valid, matches.values, 1.0)
        mpm = np.where(valid, minutes.values / matches_safe, np.nan)
        mpm_cols.append(mpm)
    mpm_matrix = np.column_stack(mpm_cols)
    result["minutes_per_match_trend_obs"] = _row_slope(mpm_matrix, t_values)

    # 9. dribble_success_weighted_obs
    numer_parts = []
    denom_parts = []
    for k in slots:
        dribbles = _slot_col(df, "Dribbles per 90", k)
        success_pct = _slot_col(df, "Successful dribbles, %", k)
        valid = dribbles.notna() & success_pct.notna()
        numer_parts.append(np.where(valid, dribbles.values * success_pct.values / 100.0, 0.0))
        denom_parts.append(np.where(valid, dribbles.values, 0.0))
    numer_sum = np.sum(np.column_stack(numer_parts), axis=1)
    denom_sum = np.sum(np.column_stack(denom_parts), axis=1)
    dribble_valid = denom_sum > 0
    denom_safe = np.where(dribble_valid, denom_sum, 1.0)
    result["dribble_success_weighted_obs"] = np.where(
        dribble_valid, numer_sum / denom_safe, np.nan
    )

    return result