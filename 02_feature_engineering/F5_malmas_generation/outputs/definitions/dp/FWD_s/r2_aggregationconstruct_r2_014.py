def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _position_zscore(df, group_col, value_col):
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    if group_col not in df.columns or value_col not in df.columns:
        return result
    groups = df[group_col]
    values = _numeric_series(df, value_col)
    valid = groups.notna() & values.notna()
    if not valid.any():
        return result
    sub_vals = values[valid]
    sub_groups = groups[valid]
    grp_mean = sub_vals.groupby(sub_groups).transform("mean")
    grp_std = sub_vals.groupby(sub_groups).transform("std")
    grp_std = grp_std.where(grp_std.notna() & (grp_std != 0))
    z = (sub_vals - grp_mean) / grp_std
    result.loc[valid] = z.astype("float64")
    return result


def _product_pct(df, count_col, pct_col):
    count = _numeric_series(df, count_col)
    pct = _numeric_series(df, pct_col)
    return count * (pct / 100.0)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    out["xg_per90_position_zscore"] = _position_zscore(df, "pos_primary", "xG per 90")

    out["defensive_duels_position_zscore"] = _position_zscore(
        df, "pos_primary", "Defensive duels per 90"
    )

    out["successful_progressive_passes_per_90"] = _product_pct(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )

    out["successful_penalty_area_passes_per_90"] = _product_pct(
        df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
    )

    out["successful_crosses_per_90"] = _product_pct(
        df, "Crosses per 90", "Accurate crosses, %"
    )

    goals = _numeric_series(df, "Goals per 90")
    touches = _numeric_series(df, "Touches in box per 90")
    valid_touches = touches.where(touches > 0)
    out["goals_per_box_touch"] = goals / valid_touches

    out["fouls_suffered_position_zscore"] = _position_zscore(
        df, "pos_primary", "Fouls suffered per 90"
    )

    out["shots_on_target_per_90"] = _product_pct(
        df, "Shots per 90", "Shots on target, %"
    )

    return out