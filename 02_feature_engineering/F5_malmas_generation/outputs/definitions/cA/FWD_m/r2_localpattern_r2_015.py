def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _guarded_ratio(num, den, invalid_extra=None, eps=0.0):
    num_arr = num.to_numpy(dtype=float)
    den_arr = den.to_numpy(dtype=float) + eps
    valid = np.isfinite(num_arr) & np.isfinite(den_arr)
    if invalid_extra is not None:
        valid = valid & ~np.asarray(invalid_extra, dtype=bool)
    den_safe = np.where(valid, den_arr, 1.0)
    num_safe = np.where(valid, num_arr, 0.0)
    return np.where(valid, num_safe / den_safe, np.nan)


def _observed_slope(df, cols, x_values):
    mat = np.column_stack([
        _numeric_col(df, c).to_numpy(dtype=float) for c in cols
    ]) if len(cols) > 0 else np.empty((len(df), 0))
    mask = np.isfinite(mat)
    y = np.where(mask, mat, 0.0)
    x = np.asarray(x_values, dtype=float)[None, :] * np.ones_like(mat)
    x = np.where(mask, x, 0.0)

    n = mask.sum(axis=1).astype(float)
    safe_n = np.where(n > 0, n, 1.0)
    mx = x.sum(axis=1) / safe_n
    my = y.sum(axis=1) / safe_n

    dx = np.where(mask, x - mx[:, None], 0.0)
    dy = np.where(mask, y - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)

    ok = (n >= 2) & (var > 0)
    var_safe = np.where(ok, var, 1.0)
    return np.where(ok, cov / var_safe, np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. In-season market momentum (slot s1)
    mv_end = _numeric_col(df, "mv_end_eur_s1")
    mv_start = _numeric_col(df, "mv_start_eur_s1")
    out["mv_in_season_momentum_s1"] = _guarded_ratio(
        mv_end, mv_start, invalid_extra=(mv_start.to_numpy(dtype=float) <= 0),
        eps=1e-6,
    )

    # 2. Attacking actions trend slope over observed slots
    att_cols = [f"Successful attacking actions per 90_s{k}" for k in range(1, 6)]
    x_vals = [-k for k in range(1, 6)]
    out["attacking_actions_trend_slope_observed"] = _observed_slope(df, att_cols, x_vals)

    # 3. Market value per attacking action (slot s1)
    att_s1 = _numeric_col(df, "Successful attacking actions per 90_s1")
    att_arr = att_s1.to_numpy(dtype=float)
    out["market_value_per_attacking_action_s1"] = _guarded_ratio(
        mv_end, att_s1, invalid_extra=(att_arr <= 0), eps=1e-6,
    )

    # 4. Offensive duels won per 90 (volume)
    duels = _numeric_col(df, "Offensive duels per 90_s1")
    duel_pct = _numeric_col(df, "Offensive duels won, %_s1")
    out["offensive_duels_won_per90_s1"] = (
        duels.to_numpy(dtype=float) * (duel_pct.to_numpy(dtype=float) / 100.0)
    )

    # 5. Last paid fee to current valuation (slot s1)
    fee = _numeric_col(df, "tm_prior_last_paid_fee_eur_s1")
    out["last_fee_to_current_valuation_s1"] = _guarded_ratio(
        fee, mv_start, invalid_extra=(mv_start.to_numpy(dtype=float) <= 0),
        eps=1e-6,
    )

    # 6. Career moves per year of age (slot s1)
    moves = _numeric_col(df, "tm_prior_move_count_s1")
    age = _numeric_col(df, "age_s1")
    out["career_moves_per_year_s1"] = _guarded_ratio(
        moves, age, invalid_extra=(age.to_numpy(dtype=float) <= 0),
    )

    # 7. Progressive carries per take-on (slot s1)
    prog = _numeric_col(df, "Progressive runs per 90_s1")
    drib = _numeric_col(df, "Dribbles per 90_s1")
    out["progressive_carry_per_takeon_s1"] = _guarded_ratio(
        prog, drib, invalid_extra=(drib.to_numpy(dtype=float) == 0),
        eps=1e-6,
    )

    # 8. Penalty-area passes share of final-third passes (slot s1)
    box_passes = _numeric_col(df, "Passes to penalty area per 90_s1")
    ft_passes = _numeric_col(df, "Passes to final third per 90_s1")
    out["final_third_to_box_ratio_s1"] = _guarded_ratio(
        box_passes, ft_passes, invalid_extra=(ft_passes.to_numpy(dtype=float) == 0),
        eps=1e-6,
    )

    # 9. Deep completion share of box-directed passes (slot s1)
    deep = _numeric_col(df, "Deep completions per 90_s1")
    out["deep_completion_share_of_box_passes_s1"] = _guarded_ratio(
        deep, box_passes, invalid_extra=(box_passes.to_numpy(dtype=float) == 0),
        eps=1e-6,
    )

    return out