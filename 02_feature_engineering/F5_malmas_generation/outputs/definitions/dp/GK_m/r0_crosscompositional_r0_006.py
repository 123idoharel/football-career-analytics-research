def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    valid_den = denominator.where(denominator > 0)
    num_valid = numerator.where(denominator > 0)
    return num_valid / valid_den


def _slot_matrix(df, base_name_template, slots=5):
    cols = []
    for k in range(1, slots + 1):
        col_name = base_name_template.format(k)
        cols.append(_get_numeric_column(df, col_name).to_numpy(dtype="float64"))
    return np.column_stack(cols)


def _row_slope_and_std(matrix):
    mask = ~np.isnan(matrix)
    W = mask.astype("float64")
    Y = np.where(mask, matrix, 0.0)
    X = np.broadcast_to(-np.arange(1, matrix.shape[1] + 1, dtype="float64"), matrix.shape)

    n = W.sum(axis=1)
    valid = n >= 2
    safe_n = np.where(valid, n, 1.0)

    xbar = (W * X).sum(axis=1) / safe_n
    ybar = Y.sum(axis=1) / safe_n

    dx = (X - xbar[:, None]) * W
    dy = (Y - ybar[:, None]) * W

    num = (dx * dy).sum(axis=1)
    den = (dx * dx).sum(axis=1)
    slope = np.where(valid & (den > 0), num / np.where(den > 0, den, 1.0), np.nan)

    ss = (dy * dy).sum(axis=1)
    safe_dof = np.where(valid, n - 1.0, 1.0)
    std = np.where(valid, np.sqrt(ss / safe_dof), np.nan)

    return slope, std


def _row_mean(matrix):
    mask = ~np.isnan(matrix)
    n = mask.sum(axis=1)
    total = np.where(mask, matrix, 0.0).sum(axis=1)
    safe_n = np.where(n > 0, n, 1)
    return np.where(n > 0, total / safe_n, np.nan)


def derive_goalkeeper_features(df):
    out = {}

    # 1. prevented_goals_per_xg_faced_s1
    pg_s1 = _get_numeric_column(df, "Prevented goals per 90_s1")
    xga_s1 = _get_numeric_column(df, "xG against per 90_s1")
    out["prevented_goals_per_xg_faced_s1"] = _safe_ratio(pg_s1, xga_s1.where(xga_s1 > 0))

    # 2. save_rate_trend_slope and save_rate_volatility
    save_matrix = _slot_matrix(df, "Save rate, %_s{}")
    slope, volatility = _row_slope_and_std(save_matrix)
    out["save_rate_trend_slope"] = pd.Series(slope, index=df.index, dtype="float64")
    out["save_rate_volatility"] = pd.Series(volatility, index=df.index, dtype="float64")

    # 3. exits_per_shot_faced_s1
    exits_s1 = _get_numeric_column(df, "Exits per 90_s1")
    shots_s1 = _get_numeric_column(df, "Shots against per 90_s1")
    out["exits_per_shot_faced_s1"] = _safe_ratio(exits_s1, shots_s1.where(shots_s1 > 0))

    # 4. long_ball_share_s1
    long_s1 = _get_numeric_column(df, "Long passes per 90_s1")
    passes_s1 = _get_numeric_column(df, "Passes per 90_s1")
    out["long_ball_share_s1"] = _safe_ratio(long_s1, passes_s1.where(passes_s1 > 0))

    # 5. xg_exposure_after_competitive_step
    tier_d = _get_numeric_column(df, "tier_d")
    tier_s1 = _get_numeric_column(df, "tier_s1")
    xga_s1_raw = _get_numeric_column(df, "xG against per 90_s1")
    out["xg_exposure_after_competitive_step"] = (tier_d - tier_s1) * xga_s1_raw

    # 6. clean_sheet_rate_x_club_level_step
    cs_s1 = _get_numeric_column(df, "clean_sheet_rate_s1")
    club_tier_s1 = _get_numeric_column(df, "club_tier_s1")
    club_tier_d = _get_numeric_column(df, "club_tier_d")
    out["clean_sheet_rate_x_club_level_step"] = cs_s1 * (club_tier_s1 - club_tier_d)

    # 7. minutes_per_appearance_s1
    minutes_s1 = _get_numeric_column(df, "minutes_s1")
    matches_s1 = _get_numeric_column(df, "matches_s1")
    out["minutes_per_appearance_s1"] = _safe_ratio(minutes_s1, matches_s1.where(matches_s1 > 0))

    # 8. injury_concentration_s1
    inj_max_s1 = _get_numeric_column(df, "inj_max_days_s1")
    inj_out_s1 = _get_numeric_column(df, "inj_days_out_s1")
    out["injury_concentration_s1"] = _safe_ratio(inj_max_s1, inj_out_s1.where(inj_out_s1 > 0))

    # 9. prevented_goals_mean_observed
    pg_matrix = _slot_matrix(df, "Prevented goals per 90_s{}")
    out["prevented_goals_mean_observed"] = pd.Series(
        _row_mean(pg_matrix), index=df.index, dtype="float64"
    )

    # 10. long_pass_accuracy_at_range
    acc_long_s1 = _get_numeric_column(df, "Accurate long passes, %_s1")
    avg_len_s1 = _get_numeric_column(df, "Average long pass length, m_s1")
    out["long_pass_accuracy_at_range"] = acc_long_s1 * avg_len_s1 / 100

    return pd.DataFrame(out, index=df.index)