def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where((denominator != 0) & np.isfinite(denominator))
    result = numerator / denom
    return result.where(np.isfinite(result))


def _product_with_pct(df, volume_col, pct_col):
    volume = _numeric_series(df, volume_col)
    pct = _numeric_series(df, pct_col)
    return volume * (pct / 100.0)


def _tier_zscore(df, value_col):
    if "tier" not in df.columns or value_col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    values = _numeric_series(df, value_col)
    grouped = values.groupby(df["tier"])
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    group_count = grouped.transform("count")
    group_std = group_std.where(group_std > 0)
    z = (values - group_mean) / group_std
    z = z.where(group_count >= 2)
    return z.where(np.isfinite(z))


def _flank_balance(df, left_col, right_col):
    left = _numeric_series(df, left_col)
    right = _numeric_series(df, right_col)
    mn = np.minimum(left, right)
    mx = np.maximum(left, right)
    mx = mx.where(mx > 0)
    ratio = mn / mx
    return ratio.where(np.isfinite(ratio))


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["won_defensive_duels_per_90"] = _product_with_pct(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    out["won_aerial_duels_per_90"] = _product_with_pct(
        df, "Aerial duels per 90", "Aerial duels won, %"
    )

    out["completed_passes_to_penalty_area_per_90"] = _product_with_pct(
        df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
    )

    out["completed_long_passes_per_90"] = _product_with_pct(
        df, "Long passes per 90", "Accurate long passes, %"
    )

    out["interceptions_z_within_tier"] = _tier_zscore(
        df, "Interceptions per 90"
    )

    out["successful_defensive_actions_z_within_tier"] = _tier_zscore(
        df, "Successful defensive actions per 90"
    )

    out["flank_crossing_balance"] = _flank_balance(
        df, "Crosses from left flank per 90", "Crosses from right flank per 90"
    )

    offensive = _numeric_series(df, "Offensive duels per 90")
    total = _numeric_series(df, "Duels per 90")
    out["offensive_duel_share_of_all_duels"] = _safe_divide(offensive, total)

    return out