def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _positive(series):
    return series.where(series > 0)


def _safe_ratio(num, den, den_must_be_positive=True):
    if den_must_be_positive:
        den = _positive(den)
    else:
        den = den.where(den.notna() & (den != 0))
    return num / den


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    goals = _get_numeric(df, "Goals per 90")
    xg = _get_numeric(df, "xG per 90")
    assists = _get_numeric(df, "Assists per 90")
    shots = _get_numeric(df, "Shots per 90")
    sot_pct = _get_numeric(df, "Shots on target, %")
    xa = _get_numeric(df, "xA per 90")
    key_passes = _get_numeric(df, "Key passes per 90")
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    inj_days = _get_numeric(df, "inj_days_out")
    inj_max = _get_numeric(df, "inj_max_days")
    aerial_duels = _get_numeric(df, "Aerial duels per 90")
    aerial_won_pct = _get_numeric(df, "Aerial duels won, %")
    height = _get_numeric(df, "height")
    mv = _get_numeric(df, "mv_start_eur")
    dribbles = _get_numeric(df, "Dribbles per 90")
    dribble_success_pct = _get_numeric(df, "Successful dribbles, %")
    prog_runs = _get_numeric(df, "Progressive runs per 90")

    # 1. finishing_overperformance_ratio
    if _has_columns(df, ["Goals per 90", "xG per 90"]):
        out["finishing_overperformance_ratio"] = _safe_ratio(goals, xg)
    else:
        out["finishing_overperformance_ratio"] = _nan_series(df)

    # 2. non_penalty_goal_share_of_xg
    # Uses "Non-penalty goals per 90" when available; otherwise falls back to
    # "Goals per 90" as the best available open-play proxy.
    if _has_columns(df, ["Goals per 90", "xG per 90"]):
        npg = _get_numeric(df, "Non-penalty goals per 90")
        if npg is None:
            npg = goals
        out["non_penalty_goal_share_of_xg"] = _safe_ratio(npg, xg)
    else:
        out["non_penalty_goal_share_of_xg"] = _nan_series(df)

    # 3. goal_contribution_orientation
    if _has_columns(df, ["Goals per 90", "Assists per 90"]):
        total_contrib = goals + assists
        out["goal_contribution_orientation"] = _safe_ratio(goals, total_contrib)
    else:
        out["goal_contribution_orientation"] = _nan_series(df)

    # 4. average_shot_quality
    avg_shot_quality = _nan_series(df)
    if _has_columns(df, ["Shots per 90", "xG per 90"]):
        avg_shot_quality = _safe_ratio(xg, shots)
    out["average_shot_quality"] = avg_shot_quality

    # 5. shot_placement_quality_index
    if _has_columns(df, ["Shots per 90", "xG per 90", "Shots on target, %"]):
        out["shot_placement_quality_index"] = sot_pct * avg_shot_quality / 100.0
    else:
        out["shot_placement_quality_index"] = _nan_series(df)

    # 6. chance_quality_per_key_pass
    if _has_columns(df, ["xA per 90", "Key passes per 90"]):
        out["chance_quality_per_key_pass"] = _safe_ratio(xa, key_passes)
    else:
        out["chance_quality_per_key_pass"] = _nan_series(df)

    # 7. minutes_per_appearance_share
    if _has_columns(df, ["minutes", "matches"]):
        out["minutes_per_appearance_share"] = _safe_ratio(minutes, matches * 90.0)
    else:
        out["minutes_per_appearance_share"] = _nan_series(df)

    # 8. injury_concentration_ratio
    if _has_columns(df, ["inj_days_out", "inj_max_days", "inj_count"]):
        out["injury_concentration_ratio"] = _safe_ratio(inj_max, inj_days)
    else:
        out["injury_concentration_ratio"] = _nan_series(df)

    # 9. within_context_goal_zscore
    if _has_columns(df, ["Goals per 90", "tier", "club_tier"]):
        grp_keys = [df["tier"], df["club_tier"]]
        goals_series = goals
        grp_mean = goals_series.groupby(grp_keys).transform("mean")
        grp_std = goals_series.groupby(grp_keys).transform("std")
        out["within_context_goal_zscore"] = _safe_ratio(
            goals_series - grp_mean, grp_std
        )
    else:
        out["within_context_goal_zscore"] = _nan_series(df)

    # 10. aerial_wins_per_90_per_height
    if _has_columns(df, ["Aerial duels per 90", "Aerial duels won, %", "height"]):
        est_wins = aerial_duels * aerial_won_pct / 100.0
        out["aerial_wins_per_90_per_height"] = _safe_ratio(est_wins, height) * 180.0
    else:
        out["aerial_wins_per_90_per_height"] = _nan_series(df)

    # 11. market_value_to_output_gap
    if _has_columns(df, ["mv_start_eur", "Goals per 90", "Assists per 90"]):
        mv_pos = mv.where(mv > 0)
        output_rate = goals + assists + 0.01
        output_pos = output_rate.where(output_rate > 0)
        out["market_value_to_output_gap"] = (
            np.log10(mv_pos) - np.log10(output_pos)
        )
    else:
        out["market_value_to_output_gap"] = _nan_series(df)

    # 12. successful_progressive_carry_rate
    if _has_columns(df, ["Successful dribbles, %", "Dribbles per 90", "Progressive runs per 90"]):
        successful_dribbles = dribbles * dribble_success_pct / 100.0
        out["successful_progressive_carry_rate"] = _safe_ratio(
            successful_dribbles, prog_runs
        )
    else:
        out["successful_progressive_carry_rate"] = _nan_series(df)

    return out