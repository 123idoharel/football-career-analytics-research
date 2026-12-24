def _get_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_ratio(num, den):
    den = den.where(den != 0)
    out = num / den
    return out.replace([np.inf, -np.inf], np.nan)


def _positive_denominator_ratio(num, den):
    den = den.where(den > 0)
    return num / den


def _within_group_z(values, groups):
    grouped = values.groupby(groups)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    z = (values - mean) / std.where(std > 0)
    return z.replace([np.inf, -np.inf], np.nan)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    tier = df["tier"] if "tier" in df.columns else pd.Series(np.nan, index=df.index)

    def_actions = _get_col(df, "Successful defensive actions per 90")
    if "tier" in df.columns and "Successful defensive actions per 90" in df.columns:
        out["def_actions_z_within_tier"] = _within_group_z(def_actions, tier)
    else:
        out["def_actions_z_within_tier"] = np.nan

    prog_passes = _get_col(df, "Progressive passes per 90")
    prog_pass_acc = _get_col(df, "Accurate progressive passes, %")
    out["successful_progressive_passes_per_90"] = prog_passes * prog_pass_acc / 100

    prog_runs = _get_col(df, "Progressive runs per 90")
    out["progressive_carry_share"] = _positive_denominator_ratio(
        prog_runs, prog_runs + prog_passes
    )

    box_passes = _get_col(df, "Passes to penalty area per 90")
    box_acc = _get_col(df, "Accurate passes to penalty area, %")
    out["successful_box_entries_per_90"] = box_passes * box_acc / 100

    crosses = _get_col(df, "Crosses per 90")
    cross_acc = _get_col(df, "Accurate crosses, %")
    out["successful_crosses_per_90"] = crosses * cross_acc / 100

    left = _get_col(df, "Crosses from left flank per 90")
    right = _get_col(df, "Crosses from right flank per 90")
    out["flank_crossing_balance"] = _positive_denominator_ratio(
        left - right, left + right
    )

    sliding = _get_col(df, "Sliding tackles per 90")
    duels = _get_col(df, "Defensive duels per 90")
    out["sliding_tackle_share"] = _positive_denominator_ratio(sliding, duels)

    off_duel_win = _get_col(df, "Offensive duels won, %")
    if "tier" in df.columns and "Offensive duels won, %" in df.columns:
        out["offensive_duel_win_z_within_tier"] = _within_group_z(off_duel_win, tier)
    else:
        out["offensive_duel_win_z_within_tier"] = np.nan

    fouls = _get_col(df, "Fouls per 90")
    out["fouls_per_defensive_action"] = _positive_denominator_ratio(fouls, def_actions)

    return out