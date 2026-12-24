def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom = pd.Series(denominator).replace(0, np.nan)
    return numerator / denom


def _fit_slopes(df, cols, t_values):
    Y = np.column_stack([
        _get_numeric(df, c).to_numpy(dtype="float64") for c in cols
    ])
    t = np.asarray(t_values, dtype="float64")
    mask = ~np.isnan(Y)
    Yz = np.where(mask, Y, 0.0)

    n = mask.sum(axis=1).astype("float64")
    st = (mask * t).sum(axis=1)
    sy = Yz.sum(axis=1)
    stt = (mask * t ** 2).sum(axis=1)
    sty = (Yz * t).sum(axis=1)

    denom = n * stt - st ** 2
    valid = (n >= 2) & (denom > 0)
    safe_denom = np.where(valid, denom, 1.0)
    slope = (n * sty - st * sy) / safe_denom
    slope = np.where(valid, slope, np.nan)
    return pd.Series(slope, index=df.index, dtype="float64")


def _derive_features(df):
    out = {}

    xa_s1 = _get_numeric(df, "xA per 90_s1")
    xg_s1 = _get_numeric(df, "xG per 90_s1")
    denom_share = xa_s1 + xg_s1
    out["creator_share_of_expected_output_s1"] = _safe_divide(xa_s1, denom_share)

    t_values = [-1, -2, -3, -4, -5]
    xa_cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    slope_xa = _fit_slopes(df, xa_cols, t_values)
    slope_xg = _fit_slopes(df, xg_cols, t_values)
    out["creation_minus_finishing_trend_slope_obs"] = slope_xa - slope_xg

    shot_assists = _get_numeric(df, "Shot assists per 90_s1")
    box_passes = _get_numeric(df, "Passes to penalty area per 90_s1")
    box_acc = _get_numeric(df, "Accurate passes to penalty area, %_s1")
    completed_box = box_passes * box_acc / 100.0
    out["shot_assist_per_completed_box_pass_s1"] = _safe_divide(shot_assists, completed_box)

    aerial = _get_numeric(df, "Aerial duels per 90_s1")
    aerial_won_pct = _get_numeric(df, "Aerial duels won, %_s1")
    head_goals = _get_numeric(df, "Head goals per 90_s1")
    goals = _get_numeric(df, "Goals per 90_s1")
    head_share = _safe_divide(head_goals, goals)
    aerial_won_volume = aerial * aerial_won_pct / 100.0
    out["aerial_goal_threat_s1"] = head_share * aerial_won_volume

    tier_s1 = _get_numeric(df, "club_tier_s1")
    tier_d = _get_numeric(df, "club_tier_d")
    tier_ratio = _safe_divide(tier_s1, tier_d)
    out["club_level_adjusted_xg_s1"] = xg_s1 * tier_ratio

    deep = _get_numeric(df, "Deep completions per 90_s1")
    key = _get_numeric(df, "Key passes per 90_s1")
    out["deep_completions_per_key_pass_s1"] = _safe_divide(deep, key)

    dribbles = _get_numeric(df, "Dribbles per 90_s1")
    succ_pct = _get_numeric(df, "Successful dribbles, %_s1")
    prog_runs = _get_numeric(df, "Progressive runs per 90_s1")
    successful_dribbles = dribbles * succ_pct / 100.0
    out["successful_dribbles_per_progressive_run_s1"] = _safe_divide(successful_dribbles, prog_runs)

    shots = _get_numeric(df, "Shots per 90_s1")
    sot_pct = _get_numeric(df, "Shots on target, %_s1")
    shots_on_target = shots * sot_pct / 100.0
    out["goals_per_shot_on_target_s1"] = _safe_divide(goals, shots_on_target)

    feature_order = [
        "creator_share_of_expected_output_s1",
        "creation_minus_finishing_trend_slope_obs",
        "shot_assist_per_completed_box_pass_s1",
        "aerial_goal_threat_s1",
        "club_level_adjusted_xg_s1",
        "deep_completions_per_key_pass_s1",
        "successful_dribbles_per_progressive_run_s1",
        "goals_per_shot_on_target_s1",
    ]
    result = pd.DataFrame(index=df.index)
    for name in feature_order:
        series = out[name]
        if not isinstance(series, pd.Series):
            series = pd.Series(series, index=df.index)
        result[name] = series.astype("float64")
    return result


def derive_features(df):
    return _derive_features(df)