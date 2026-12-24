def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _group_zscore(df, group_col, value_col):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if group_col not in df.columns or value_col not in df.columns:
        return out
    values = _numeric_column(df, value_col)
    groups = df[group_col]
    group_mean = values.groupby(groups).transform("mean")
    group_std = values.groupby(groups).transform("std")
    z = (values - group_mean) / group_std
    valid = (
        values.notna()
        & groups.notna()
        & group_std.notna()
        & (group_std != 0)
    )
    z = z.where(valid)
    z = z.replace([np.inf, -np.inf], np.nan)
    return z


def _safe_divide(numerator, denominator):
    denominator = denominator.replace(0, np.nan)
    result = numerator / denominator
    return result.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    goals_p90 = _numeric_column(df, "Goals per 90")
    xg_p90 = _numeric_column(df, "xG per 90")
    result["goal_minus_xg_per90"] = goals_p90 - xg_p90

    off_duels_p90 = _numeric_column(df, "Offensive duels per 90")
    off_duels_pct = _numeric_column(df, "Offensive duels won, %")
    result["offensive_duels_won_per90"] = off_duels_p90 * (off_duels_pct / 100)

    result["box_touch_position_zscore"] = _group_zscore(
        df, "pos_primary", "Touches in box per 90"
    )

    result["shot_volume_position_zscore"] = _group_zscore(
        df, "pos_primary", "Shots per 90"
    )

    result["progressive_pass_destination_zscore"] = _group_zscore(
        df, "club_tier_d", "Progressive passes per 90"
    )

    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    result["minutes_per_appearance"] = _safe_divide(minutes, matches)

    inj_days = _numeric_column(df, "inj_days_out")
    result["injury_days_per_appearance"] = _safe_divide(inj_days, matches)

    aerial_p90 = _numeric_column(df, "Aerial duels per 90")
    aerial_pct = _numeric_column(df, "Aerial duels won, %")
    result["aerial_duels_won_per90"] = aerial_p90 * (aerial_pct / 100)

    return result