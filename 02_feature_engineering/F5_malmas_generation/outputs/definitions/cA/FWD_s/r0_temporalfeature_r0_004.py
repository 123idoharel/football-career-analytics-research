def _get_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _safe_div(num, den):
    den = den.where(den > 0)
    return num / den


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    goals = _get_col(df, "Goals per 90")
    xg = _get_col(df, "xG per 90")
    shots = _get_col(df, "Shots per 90")
    assists = _get_col(df, "Assists per 90")
    xa = _get_col(df, "xA per 90")
    npg = _get_col(df, "Non-penalty goals per 90")
    minutes = _get_col(df, "minutes")
    matches = _get_col(df, "matches")
    inj = _get_col(df, "inj_days_out")
    prog_runs = _get_col(df, "Progressive runs per 90")
    prog_passes = _get_col(df, "Progressive passes per 90")
    dribbles = _get_col(df, "Dribbles per 90")
    dribble_pct = _get_col(df, "Successful dribbles, %")

    # finishing_over_xg_per90
    if _has_cols(df, ["Goals per 90", "xG per 90"]):
        out["finishing_over_xg_per90"] = goals - xg
    else:
        out["finishing_over_xg_per90"] = np.nan

    # xg_per90_pct_rank_within_level
    if _has_cols(df, ["xG per 90", "tier", "club_tier"]):
        out["xg_per90_pct_rank_within_level"] = (
            xg.groupby([df["tier"], df["club_tier"]])
            .rank(pct=True, method="average")
        )
    else:
        out["xg_per90_pct_rank_within_level"] = np.nan

    # avg_shot_quality_xg
    if _has_cols(df, ["xG per 90", "Shots per 90"]):
        out["avg_shot_quality_xg"] = _safe_div(xg, shots)
    else:
        out["avg_shot_quality_xg"] = np.nan

    # assists_over_xa_per90
    if _has_cols(df, ["Assists per 90", "xA per 90"]):
        out["assists_over_xa_per90"] = assists - xa
    else:
        out["assists_over_xa_per90"] = np.nan

    # penalty_goal_share
    if _has_cols(df, ["Goals per 90", "Non-penalty goals per 90"]):
        out["penalty_goal_share"] = _safe_div(goals - npg, goals)
    else:
        out["penalty_goal_share"] = np.nan

    # minutes_per_appearance
    if _has_cols(df, ["minutes", "matches"]):
        out["minutes_per_appearance"] = _safe_div(minutes, matches)
    else:
        out["minutes_per_appearance"] = np.nan

    # injury_days_per_1000_min
    if _has_cols(df, ["inj_days_out", "minutes"]):
        out["injury_days_per_1000_min"] = _safe_div(inj, minutes) * 1000
    else:
        out["injury_days_per_1000_min"] = np.nan

    # progressive_carry_share
    if _has_cols(df, ["Progressive runs per 90", "Progressive passes per 90"]):
        total_prog = prog_runs + prog_passes
        out["progressive_carry_share"] = _safe_div(prog_runs, total_prog)
    else:
        out["progressive_carry_share"] = np.nan

    # successful_dribbles_per90
    if _has_cols(df, ["Dribbles per 90", "Successful dribbles, %"]):
        out["successful_dribbles_per90"] = dribbles * dribble_pct / 100
    else:
        out["successful_dribbles_per90"] = np.nan

    return out