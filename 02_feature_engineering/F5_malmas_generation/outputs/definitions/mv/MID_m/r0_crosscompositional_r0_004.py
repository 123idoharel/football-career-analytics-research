def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_all_columns(df, col_names):
    return all(c in df.columns for c in col_names)


def _safe_log_ratio(numerator, denominator):
    valid = (numerator > 0) & (denominator > 0)
    ratio = (numerator / denominator).where(valid)
    return np.log(ratio)


def _neg_recency_slope(value_df):
    Y = value_df.to_numpy(dtype=float)
    k = np.arange(1, Y.shape[1] + 1, dtype=float)
    Xb = np.broadcast_to(-k, Y.shape)
    M = ~np.isnan(Y)
    n = M.sum(axis=1)
    n_safe = np.where(n > 0, n, 1)
    Y0 = np.where(M, Y, 0.0)
    xbar = np.where(M, Xb, 0.0).sum(axis=1) / n_safe
    ybar = Y0.sum(axis=1) / n_safe
    dx = np.where(M, Xb - xbar[:, None], 0.0)
    dy = np.where(M, Y0 - ybar[:, None], 0.0)
    num = (dx * dy).sum(axis=1)
    den = (dx * dx).sum(axis=1)
    den_safe = np.where(den > 0, den, 1.0)
    slope = np.where(den > 0, num / den_safe, np.nan)
    slope = np.where(n >= 2, slope, np.nan)
    return pd.Series(-slope, index=value_df.index, dtype=float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. valuation_headroom_vs_career_peak_s1
    if _has_all_columns(df, ["mv_season_end_eur_s1", "tm_prior_max_fee_eur_s1"]):
        mv_end_s1 = _get_numeric_column(df, "mv_season_end_eur_s1")
        peak_fee = _get_numeric_column(df, "tm_prior_max_fee_eur_s1")
        out["valuation_headroom_vs_career_peak_s1"] = _safe_log_ratio(mv_end_s1, peak_fee)
    else:
        out["valuation_headroom_vs_career_peak_s1"] = np.nan

    # 2. environment_shift_valuation_x_tier_s1_s2
    required = ["mv_season_start_eur_s1", "mv_season_end_eur_s2", "tier_s1", "tier_s2"]
    if _has_all_columns(df, required):
        mv_start_s1 = _get_numeric_column(df, "mv_season_start_eur_s1")
        mv_end_s2 = _get_numeric_column(df, "mv_season_end_eur_s2")
        tier_s1 = _get_numeric_column(df, "tier_s1")
        tier_s2 = _get_numeric_column(df, "tier_s2")
        log_jump = _safe_log_ratio(mv_start_s1, mv_end_s2)
        out["environment_shift_valuation_x_tier_s1_s2"] = np.sign(tier_s2 - tier_s1) * log_jump
    else:
        out["environment_shift_valuation_x_tier_s1_s2"] = np.nan

    # 3. strength_adjusted_key_passes_s1
    if _has_all_columns(df, ["Key passes per 90_s1", "tier_s1"]):
        kp = _get_numeric_column(df, "Key passes per 90_s1")
        tier = _get_numeric_column(df, "tier_s1")
        out["strength_adjusted_key_passes_s1"] = kp * (9 - tier)
    else:
        out["strength_adjusted_key_passes_s1"] = np.nan

    # 4. assist_luck_gap_s1
    if _has_all_columns(df, ["xA per 90_s1", "Assists per 90_s1"]):
        xa = _get_numeric_column(df, "xA per 90_s1")
        assists = _get_numeric_column(df, "Assists per 90_s1")
        out["assist_luck_gap_s1"] = assists - xa
    else:
        out["assist_luck_gap_s1"] = np.nan

    # 5. successful_progressive_passes_per_90_s1
    if _has_all_columns(df, ["Progressive passes per 90_s1", "Accurate progressive passes, %_s1"]):
        prog = _get_numeric_column(df, "Progressive passes per 90_s1")
        acc = _get_numeric_column(df, "Accurate progressive passes, %_s1")
        out["successful_progressive_passes_per_90_s1"] = prog * acc / 100.0
    else:
        out["successful_progressive_passes_per_90_s1"] = np.nan

    # 6. xA_trajectory_slope
    xa_cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    xa_matrix = pd.DataFrame({c: _get_numeric_column(df, c) for c in xa_cols}, index=df.index)
    out["xA_trajectory_slope"] = _neg_recency_slope(xa_matrix)

    # 7. progressive_accuracy_consistency
    acc_cols = [f"Accurate progressive passes, %_s{k}" for k in range(1, 6)]
    acc_matrix = pd.DataFrame({c: _get_numeric_column(df, c) for c in acc_cols}, index=df.index)
    counts = acc_matrix.notna().sum(axis=1)
    acc_mean = acc_matrix.mean(axis=1, skipna=True)
    acc_std = acc_matrix.std(axis=1, ddof=1, skipna=True)
    mean_safe = acc_mean.where(acc_mean != 0)
    cv = acc_std / mean_safe
    out["progressive_accuracy_consistency"] = cv.where(counts >= 2)

    # 8. won_defensive_duels_per_90_s1
    if _has_all_columns(df, ["Defensive duels per 90_s1", "Defensive duels won, %_s1"]):
        dd = _get_numeric_column(df, "Defensive duels per 90_s1")
        ddw = _get_numeric_column(df, "Defensive duels won, %_s1")
        out["won_defensive_duels_per_90_s1"] = dd * ddw / 100.0
    else:
        out["won_defensive_duels_per_90_s1"] = np.nan

    # 9. injury_adjusted_minutes_per_match_s1
    if _has_all_columns(df, ["minutes_s1", "matches_s1", "inj_count_s1"]):
        minutes = _get_numeric_column(df, "minutes_s1")
        matches = _get_numeric_column(df, "matches_s1")
        inj = _get_numeric_column(df, "inj_count_s1")
        matches_valid = matches.where(matches != 0)
        out["injury_adjusted_minutes_per_match_s1"] = (minutes / matches_valid) / (1 + inj)
    else:
        out["injury_adjusted_minutes_per_match_s1"] = np.nan

    # 10. finishing_luck_gap_s1
    if _has_all_columns(df, ["Goals per 90_s1", "xG per 90_s1"]):
        goals = _get_numeric_column(df, "Goals per 90_s1")
        xg = _get_numeric_column(df, "xG per 90_s1")
        out["finishing_luck_gap_s1"] = goals - xg
    else:
        out["finishing_luck_gap_s1"] = np.nan

    return out