def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _within_tier_zscore(df, col):
    x = _numeric_col(df, col)
    if x is None or "tier" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    grouped = x.groupby(df["tier"])
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    std = std.where(std != 0)
    return (x - mean) / std


def _within_tier_percentile(df, col):
    x = _numeric_col(df, col)
    if x is None or "tier" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return x.groupby(df["tier"]).rank(pct=True)


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["key_passes_tier_zscore"] = _within_tier_zscore(df, "Key passes per 90")

    if "mv_end_eur" in df.columns and "mv_start_eur" in df.columns:
        mv_end = pd.to_numeric(df["mv_end_eur"], errors="coerce")
        mv_start = pd.to_numeric(df["mv_start_eur"], errors="coerce")
        out["market_value_growth_ratio"] = _safe_ratio(mv_end, mv_start)
    else:
        out["market_value_growth_ratio"] = np.nan

    out["attacking_actions_tier_percentile"] = _within_tier_percentile(
        df, "Successful attacking actions per 90"
    )

    if "Goals per 90" in df.columns and "xG per 90" in df.columns:
        goals = pd.to_numeric(df["Goals per 90"], errors="coerce")
        xg = pd.to_numeric(df["xG per 90"], errors="coerce")
        out["goal_output_over_xg"] = goals - xg
    else:
        out["goal_output_over_xg"] = np.nan

    out["penalty_area_passes_tier_zscore"] = _within_tier_zscore(
        df, "Passes to penalty area per 90"
    )

    out["defensive_duel_win_tier_zscore"] = _within_tier_zscore(
        df, "Defensive duels won, %"
    )

    if "minutes" in df.columns and "matches" in df.columns:
        minutes = pd.to_numeric(df["minutes"], errors="coerce")
        matches = pd.to_numeric(df["matches"], errors="coerce")
        out["minutes_per_appearance"] = _safe_ratio(minutes, matches)
    else:
        out["minutes_per_appearance"] = np.nan

    out["pass_accuracy_tier_zscore"] = _within_tier_zscore(df, "Accurate passes, %")

    return out