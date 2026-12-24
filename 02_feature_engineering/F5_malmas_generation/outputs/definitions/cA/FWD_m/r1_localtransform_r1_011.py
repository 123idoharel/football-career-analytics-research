SLOTS = [1, 2, 3, 4, 5]


def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_frame(df, prefix):
    return pd.DataFrame(
        {k: _numeric_col(df, f"{prefix}_s{k}") for k in SLOTS},
        index=df.index,
        dtype="float64",
    )


def _row_mean_or_nan(values):
    return values.mean(axis=1, skipna=True)


def _shots_per90_slope(shots):
    Y = shots.to_numpy(dtype="float64")
    M = (~np.isnan(Y)).astype("float64")
    Y0 = np.where(np.isnan(Y), 0.0, Y)
    X = np.array([-k for k in SLOTS], dtype="float64")[None, :]

    n = M.sum(axis=1)
    n_safe = np.where(n > 0, n, np.nan)

    xbar = (M * X).sum(axis=1) / n_safe
    ybar = (M * Y0).sum(axis=1) / n_safe

    dx = X - xbar[:, None]
    dy = Y0 - ybar[:, None]

    cov = (M * dx * dy).sum(axis=1)
    var = (M * dx ** 2).sum(axis=1)

    valid = (n >= 2) & (var > 0)
    var_safe = np.where(valid, var, np.nan)
    slope = cov / var_safe
    return pd.Series(slope, index=shots.index, dtype="float64")


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. xg_per90_at_top_tier_mean
    xg = _slot_frame(df, "xG per 90")
    tier = _slot_frame(df, "tier")
    top_mask = (tier == 1) & xg.notna()
    xg_top = xg.where(top_mask)
    out["xg_per90_at_top_tier_mean"] = _row_mean_or_nan(xg_top)

    # 2. touch_to_shot_conversion_mean
    shots = _slot_frame(df, "Shots per 90")
    touches = _slot_frame(df, "Touches in box per 90")
    conv_mask = (touches > 0) & shots.notna() & touches.notna()
    conv = (shots / touches).where(conv_mask)
    out["touch_to_shot_conversion_mean"] = _row_mean_or_nan(conv)

    # 3. successful_dribbles_per90_mean
    dribbles = _slot_frame(df, "Dribbles per 90")
    succ_pct = _slot_frame(df, "Successful dribbles, %")
    succ_mask = dribbles.notna() & succ_pct.notna()
    succ_dribbles = (dribbles * succ_pct / 100.0).where(succ_mask)
    out["successful_dribbles_per90_mean"] = _row_mean_or_nan(succ_dribbles)

    # 4. offensive_duel_win_rate_mean
    duel_pct = _slot_frame(df, "Offensive duels won, %")
    out["offensive_duel_win_rate_mean"] = _row_mean_or_nan(duel_pct)

    # 5. market_value_season_growth_mean
    mv_start = _slot_frame(df, "mv_start_eur")
    mv_end = _slot_frame(df, "mv_end_eur")
    growth_mask = (mv_start > 0) & mv_end.notna()
    growth = (mv_end / mv_start - 1.0).where(growth_mask)
    out["market_value_season_growth_mean"] = _row_mean_or_nan(growth)

    # 6. shots_per90_trend_slope
    out["shots_per90_trend_slope"] = _shots_per90_slope(shots)

    return out[[
        "xg_per90_at_top_tier_mean",
        "touch_to_shot_conversion_mean",
        "successful_dribbles_per90_mean",
        "offensive_duel_win_rate_mean",
        "market_value_season_growth_mean",
        "shots_per90_trend_slope",
    ]]