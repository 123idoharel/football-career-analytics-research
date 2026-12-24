def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _group_zscore(df, group_col, value_col):
    values = _numeric(df, value_col)
    grouped = values.groupby(df[group_col])
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    valid_std = std.where(std > 0)
    return (values - mean) / valid_std


def _group_pct_rank(df, group_col, value_col):
    values = _numeric(df, value_col)
    return values.groupby(df[group_col]).rank(pct=True)


def _group_gap_from_mean(df, group_col, value_col):
    values = _numeric(df, value_col)
    group_mean = values.groupby(df[group_col]).transform("mean")
    return values - group_mean


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    if _has_columns(df, ["tier", "xG per 90"]):
        out["xG_per90_z_within_tier"] = _group_zscore(df, "tier", "xG per 90")

    if _has_columns(df, ["club_tier", "xA per 90"]):
        out["xA_per90_pct_rank_within_club_tier"] = _group_pct_rank(
            df, "club_tier", "xA per 90"
        )

    if _has_columns(df, ["tier", "Touches in box per 90"]):
        out["box_touch_z_within_tier"] = _group_zscore(
            df, "tier", "Touches in box per 90"
        )

    if _has_columns(df, ["tier", "minutes"]):
        out["minutes_pct_rank_within_tier"] = _group_pct_rank(
            df, "tier", "minutes"
        )

    if _has_columns(df, ["club_tier", "Progressive passes per 90"]):
        out["prog_passes_z_within_club_tier"] = _group_zscore(
            df, "club_tier", "Progressive passes per 90"
        )

    if _has_columns(df, ["tier", "Successful dribbles, %"]):
        out["dribble_success_gap_from_tier_mean"] = _group_gap_from_mean(
            df, "tier", "Successful dribbles, %"
        )

    if _has_columns(df, ["club_tier", "Shots on target, %"]):
        out["shot_accuracy_gap_from_club_tier_mean"] = _group_gap_from_mean(
            df, "club_tier", "Shots on target, %"
        )

    if _has_columns(df, ["tier", "Offensive duels won, %"]):
        out["off_duel_win_z_within_tier"] = _group_zscore(
            df, "tier", "Offensive duels won, %"
        )

    return out