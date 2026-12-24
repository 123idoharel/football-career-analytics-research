def _get_numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(numerator, denominator):
    denominator_safe = denominator.where(denominator != 0)
    return numerator / denominator_safe


def _observed_slope(frame, x_values):
    values = frame.to_numpy(dtype=float)
    mask = ~np.isnan(values)
    values_zero_filled = np.where(mask, values, 0.0)
    x_matrix = np.broadcast_to(np.asarray(x_values, dtype=float), values.shape)

    n = mask.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, np.nan)

    mean_x = (np.where(mask, x_matrix, 0.0)).sum(axis=1) / n_safe
    mean_y = values_zero_filled.sum(axis=1) / n_safe

    dx = np.where(mask, x_matrix - mean_x[:, None], 0.0)
    dy = np.where(mask, values - mean_y[:, None], 0.0)

    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)

    valid = (n >= 2) & (var > 0)
    var_safe = np.where(var > 0, var, 1.0)
    slope = np.where(valid, cov / var_safe, np.nan)
    return pd.Series(slope, index=frame.index, dtype=float)


def engineer_features(df):
    required_columns = [
        "mv_end_eur_s1",
        "tm_prior_max_fee_eur_s1",
        "Passes to penalty area per 90_s1",
        "Accurate passes to penalty area, %_s1",
        "Dribbles per 90_s1",
        "Successful dribbles, %_s1",
        "Offensive duels per 90_s1",
        "Offensive duels won, %_s1",
        "xA per 90_s1",
        "Key passes per 90_s1",
        "Head goals per 90_s1",
        "Goals per 90_s1",
        "PAdj Interceptions_s1",
        "Defensive duels per 90_s1",
        "age_s1",
        "Key passes per 90_s2",
        "Key passes per 90_s3",
        "Key passes per 90_s4",
        "Key passes per 90_s5",
        "Aerial duels per 90_s1",
        "Aerial duels won, %_s1",
        "height",
    ]
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        # Missing base columns yield NaN outputs rather than errors.
        pass

    mv_end = _get_numeric_column(df, "mv_end_eur_s1")
    tm_prior_max = _get_numeric_column(df, "tm_prior_max_fee_eur_s1")

    box_passes_per90 = _get_numeric_column(df, "Passes to penalty area per 90_s1")
    box_passes_acc = _get_numeric_column(df, "Accurate passes to penalty area, %_s1")

    dribbles_per90 = _get_numeric_column(df, "Dribbles per 90_s1")
    dribble_success = _get_numeric_column(df, "Successful dribbles, %_s1")

    off_duels_per90 = _get_numeric_column(df, "Offensive duels per 90_s1")
    off_duels_won = _get_numeric_column(df, "Offensive duels won, %_s1")

    xa_per90 = _get_numeric_column(df, "xA per 90_s1")
    key_passes_s1 = _get_numeric_column(df, "Key passes per 90_s1")

    head_goals_per90 = _get_numeric_column(df, "Head goals per 90_s1")
    goals_per90 = _get_numeric_column(df, "Goals per 90_s1")

    padj_interceptions = _get_numeric_column(df, "PAdj Interceptions_s1")
    def_duels_per90 = _get_numeric_column(df, "Defensive duels per 90_s1")

    age = _get_numeric_column(df, "age_s1")

    aerial_duels_per90 = _get_numeric_column(df, "Aerial duels per 90_s1")
    aerial_won_pct = _get_numeric_column(df, "Aerial duels won, %_s1")
    height = _get_numeric_column(df, "height")

    key_pass_slots = pd.DataFrame(
        {
            "s1": key_passes_s1,
            "s2": _get_numeric_column(df, "Key passes per 90_s2"),
            "s3": _get_numeric_column(df, "Key passes per 90_s3"),
            "s4": _get_numeric_column(df, "Key passes per 90_s4"),
            "s5": _get_numeric_column(df, "Key passes per 90_s5"),
        },
        index=df.index,
    )

    market_valuation_vs_career_peak = _safe_divide(mv_end, tm_prior_max + 1e-6)
    market_valuation_vs_career_peak = market_valuation_vs_career_peak.where(
        tm_prior_max != 0
    )

    accurate_box_passes_per90 = box_passes_per90 * (box_passes_acc / 100.0)

    successful_dribbles_per90 = dribbles_per90 * (dribble_success / 100.0)

    offensive_duels_won_per90 = off_duels_per90 * (off_duels_won / 100.0)

    xa_per_key_pass = _safe_divide(xa_per90, key_passes_s1 + 1e-6)

    header_share_of_goals = _safe_divide(head_goals_per90, goals_per90 + 1e-6)
    header_share_of_goals = header_share_of_goals.where(goals_per90 != 0)

    interceptions_per_defensive_duel = _safe_divide(
        padj_interceptions, def_duels_per90 + 1e-6
    )

    market_value_per_age_year = _safe_divide(mv_end, age + 1e-6)

    key_pass_trend_slope = _observed_slope(
        key_pass_slots[["s1", "s2", "s3", "s4", "s5"]],
        [-1.0, -2.0, -3.0, -4.0, -5.0],
    )

    aerial_wins_per90 = aerial_duels_per90 * (aerial_won_pct / 100.0)
    aerial_wins_per90_height_adjusted = _safe_divide(
        aerial_wins_per90, height / 180.0
    )
    aerial_wins_per90_height_adjusted = aerial_wins_per90_height_adjusted.where(
        height != 0
    )

    result = pd.DataFrame(
        {
            "market_valuation_vs_career_peak_s1": market_valuation_vs_career_peak,
            "accurate_box_passes_per90_s1": accurate_box_passes_per90,
            "successful_dribbles_per90_s1": successful_dribbles_per90,
            "offensive_duels_won_per90_s1": offensive_duels_won_per90,
            "xa_per_key_pass_s1": xa_per_key_pass,
            "header_share_of_goals_s1": header_share_of_goals,
            "interceptions_per_defensive_duel_s1": interceptions_per_defensive_duel,
            "market_value_per_age_year_s1": market_value_per_age_year,
            "key_pass_trend_slope_observed": key_pass_trend_slope,
            "aerial_wins_per90_height_adjusted_s1": aerial_wins_per90_height_adjusted,
        },
        index=df.index,
    )

    return result