def _safe_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _product_per_100(df, rate_col, pct_col):
    if not _has_columns(df, [rate_col, pct_col]):
        return _nan_series(df)
    rate = _safe_numeric(df, rate_col)
    pct = _safe_numeric(df, pct_col)
    return rate * pct / 100.0


def _tier_zscore(df, value_col, tier_col="tier"):
    if not _has_columns(df, [value_col, tier_col]):
        return _nan_series(df)
    values = _safe_numeric(df, value_col)
    tiers = df[tier_col]
    grp_mean = values.groupby(tiers).transform("mean")
    grp_std = values.groupby(tiers).transform("std")
    z = (values - grp_mean) / grp_std
    z = z.where(grp_std > 0)
    return z


def _log1p_nonneg(df, col):
    if col not in df.columns:
        return _nan_series(df)
    x = _safe_numeric(df, col)
    x = x.where(x >= 0)
    return np.log1p(x)


def derive_defender_features(df):
    out = pd.DataFrame(index=df.index)

    out["accurate_vertical_passes_per_90"] = _product_per_100(
        df, "Vertical passes per 90", "Accurate vertical passes, %"
    )

    out["vertical_pass_accuracy_tier_z"] = _tier_zscore(
        df, "Accurate vertical passes, %"
    )

    out["accurate_crosses_per_90"] = _product_per_100(
        df, "Crosses per 90", "Accurate crosses, %"
    )

    out["accurate_final_third_passes_per_90"] = _product_per_100(
        df, "Passes to final third per 90", "Accurate passes to final third, %"
    )

    out["defensive_actions_tier_z"] = _tier_zscore(
        df, "Successful defensive actions per 90"
    )

    out["long_pass_accuracy_tier_z"] = _tier_zscore(
        df, "Accurate long passes, %"
    )

    out["log1p_crosses_to_goalie_box_per_90"] = _log1p_nonneg(
        df, "Crosses to goalie box per 90"
    )

    return out