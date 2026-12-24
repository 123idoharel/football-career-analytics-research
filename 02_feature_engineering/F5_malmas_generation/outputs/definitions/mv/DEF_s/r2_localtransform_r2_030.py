def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _group_z_within(df, value_col, group_col):
    values = pd.to_numeric(df[value_col], errors="coerce")
    grouped = values.groupby(df[group_col])
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    group_std = group_std.where(group_std > 0)
    return (values - group_mean) / group_std


def _safe_log1p(series):
    values = pd.to_numeric(series, errors="coerce")
    values = values.where(values > -1)
    return pd.Series(np.log1p(values.to_numpy(dtype=float)), index=series.index)


def _pass_volume_completion_rank(df):
    passes = pd.to_numeric(df["Passes per 90"], errors="coerce")
    accuracy = pd.to_numeric(df["Accurate passes, %"], errors="coerce")
    completed_volume = passes * accuracy / 100
    tmp = pd.DataFrame(
        {"completed_volume": completed_volume, "tier": df["tier"]},
        index=df.index,
    )
    return tmp.groupby("tier")["completed_volume"].rank(pct=True)


def _shot_on_target_rate(df):
    shots = pd.to_numeric(df["Shots per 90"], errors="coerce")
    sot_pct = pd.to_numeric(df["Shots on target, %"], errors="coerce")
    return shots * sot_pct / 100


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # pass_completion_z_within_tier
    if _has_columns(df, ["Accurate passes, %", "tier"]):
        out["pass_completion_z_within_tier"] = _group_z_within(
            df, "Accurate passes, %", "tier"
        )
    else:
        out["pass_completion_z_within_tier"] = np.nan

    # aerial_win_rate_z_within_tier
    if _has_columns(df, ["Aerial duels won, %", "tier"]):
        out["aerial_win_rate_z_within_tier"] = _group_z_within(
            df, "Aerial duels won, %", "tier"
        )
    else:
        out["aerial_win_rate_z_within_tier"] = np.nan

    # box_touches_z_within_tier
    if _has_columns(df, ["Touches in box per 90", "tier"]):
        out["box_touches_z_within_tier"] = _group_z_within(
            df, "Touches in box per 90", "tier"
        )
    else:
        out["box_touches_z_within_tier"] = np.nan

    # log1p_deep_completed_crosses_per_90
    if _has_columns(df, ["Deep completed crosses per 90"]):
        out["log1p_deep_completed_crosses_per_90"] = _safe_log1p(
            df["Deep completed crosses per 90"]
        )
    else:
        out["log1p_deep_completed_crosses_per_90"] = np.nan

    # log1p_shot_assists_per_90
    if _has_columns(df, ["Shot assists per 90"]):
        out["log1p_shot_assists_per_90"] = _safe_log1p(df["Shot assists per 90"])
    else:
        out["log1p_shot_assists_per_90"] = np.nan

    # log1p_fouls_suffered_per_90
    if _has_columns(df, ["Fouls suffered per 90"]):
        out["log1p_fouls_suffered_per_90"] = _safe_log1p(df["Fouls suffered per 90"])
    else:
        out["log1p_fouls_suffered_per_90"] = np.nan

    # progressive_runs_z_within_tier
    if _has_columns(df, ["Progressive runs per 90", "tier"]):
        out["progressive_runs_z_within_tier"] = _group_z_within(
            df, "Progressive runs per 90", "tier"
        )
    else:
        out["progressive_runs_z_within_tier"] = np.nan

    # pass_volume_completion_rank_within_tier
    if _has_columns(df, ["Accurate passes, %", "Passes per 90", "tier"]):
        out["pass_volume_completion_rank_within_tier"] = _pass_volume_completion_rank(df)
    else:
        out["pass_volume_completion_rank_within_tier"] = np.nan

    # shot_on_target_rate_for_defenders
    if _has_columns(df, ["Shots on target, %", "Shots per 90"]):
        out["shot_on_target_rate_for_defenders"] = _shot_on_target_rate(df)
    else:
        out["shot_on_target_rate_for_defenders"] = np.nan

    return out