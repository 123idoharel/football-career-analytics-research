def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _group_zscore(df, value_col, group_col):
    values = _numeric(df, value_col)
    groups = df[group_col]
    grouped = values.groupby(groups)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    std = std.where(std != 0)
    return (values - mean) / std


def _product_pct(df, base_col, pct_col):
    base = _numeric(df, base_col)
    pct = _numeric(df, pct_col)
    return base * (pct / 100.0)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # xg_per90_pos_zscore
    if _has_columns(df, ["xG per 90", "pos_primary"]):
        out["xg_per90_pos_zscore"] = _group_zscore(df, "xG per 90", "pos_primary")
    else:
        out["xg_per90_pos_zscore"] = np.nan

    # penalty_area_delivery_effective
    if _has_columns(df, ["Accurate passes to penalty area, %", "Passes to penalty area per 90"]):
        out["penalty_area_delivery_effective"] = _product_pct(
            df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
        )
    else:
        out["penalty_area_delivery_effective"] = np.nan

    # market_value_tier_pct_rank
    if _has_columns(df, ["mv_season_start_eur", "tier"]):
        mv = _numeric(df, "mv_season_start_eur")
        out["market_value_tier_pct_rank"] = mv.groupby(df["tier"]).rank(pct=True)
    else:
        out["market_value_tier_pct_rank"] = np.nan

    # shots_on_target_per90
    if _has_columns(df, ["Shots per 90", "Shots on target, %"]):
        out["shots_on_target_per90"] = _product_pct(
            df, "Shots per 90", "Shots on target, %"
        )
    else:
        out["shots_on_target_per90"] = np.nan

    # final_third_entries_effective
    if _has_columns(df, ["Passes to final third per 90", "Accurate passes to final third, %"]):
        out["final_third_entries_effective"] = _product_pct(
            df, "Passes to final third per 90", "Accurate passes to final third, %"
        )
    else:
        out["final_third_entries_effective"] = np.nan

    # deep_cross_share
    if _has_columns(df, ["Deep completed crosses per 90", "Crosses per 90"]):
        deep = _numeric(df, "Deep completed crosses per 90")
        crosses = _numeric(df, "Crosses per 90")
        valid = crosses > 0
        out["deep_cross_share"] = (deep / crosses.where(valid)).where(valid)
    else:
        out["deep_cross_share"] = np.nan

    # progressive_passes_pos_zscore
    if _has_columns(df, ["Progressive passes per 90", "pos_primary"]):
        out["progressive_passes_pos_zscore"] = _group_zscore(
            df, "Progressive passes per 90", "pos_primary"
        )
    else:
        out["progressive_passes_pos_zscore"] = np.nan

    # defensive_duels_pos_zscore
    if _has_columns(df, ["Defensive duels per 90", "pos_primary"]):
        out["defensive_duels_pos_zscore"] = _group_zscore(
            df, "Defensive duels per 90", "pos_primary"
        )
    else:
        out["defensive_duels_pos_zscore"] = np.nan

    # aerial_involvement_pos_zscore
    if _has_columns(df, ["Aerial duels per 90", "pos_primary"]):
        out["aerial_involvement_pos_zscore"] = _group_zscore(
            df, "Aerial duels per 90", "pos_primary"
        )
    else:
        out["aerial_involvement_pos_zscore"] = np.nan

    return out