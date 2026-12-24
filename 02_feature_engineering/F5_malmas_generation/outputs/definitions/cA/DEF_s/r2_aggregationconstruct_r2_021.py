def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _product_feature(df, volume_col, pct_col):
    if not _has_columns(df, [volume_col, pct_col]):
        return _nan_series(df)
    vol = _numeric(df, volume_col)
    pct = _numeric(df, pct_col)
    out = vol * (pct / 100.0)
    return out.replace([np.inf, -np.inf], np.nan)


def _ratio_to_tier_median(df, value_col):
    if not _has_columns(df, ["tier", value_col]):
        return _nan_series(df)
    vals = _numeric(df, value_col)
    med = vals.groupby(df["tier"]).transform("median")
    valid = med.notna() & np.isfinite(med) & (med != 0)
    out = vals / med.where(valid)
    out = out.where(valid)
    return out.replace([np.inf, -np.inf], np.nan)


def _z_within_tier(df, value_col):
    if not _has_columns(df, ["tier", value_col]):
        return _nan_series(df)
    vals = _numeric(df, value_col)
    grp = vals.groupby(df["tier"])
    mean = grp.transform("mean")
    std = grp.transform("std")
    count = grp.transform("count")
    valid = std.notna() & np.isfinite(std) & (std != 0) & (count >= 2)
    z = (vals - mean) / std.where(valid)
    z = z.where(valid)
    return z.replace([np.inf, -np.inf], np.nan)


def _pct_rank_within_tier(df, value_col):
    if not _has_columns(df, ["tier", value_col]):
        return _nan_series(df)
    vals = _numeric(df, value_col)
    grp = vals.groupby(df["tier"])
    count = grp.transform("count")
    ranks = grp.rank(pct=True)
    return ranks.where((count >= 2) & vals.notna())


def derive_defensive_features(df):
    out = pd.DataFrame(index=df.index)

    out["aerial_duels_won_per_90"] = _product_feature(
        df, "Aerial duels per 90", "Aerial duels won, %"
    )
    out["aerial_duel_workload_ratio_to_tier_median"] = _ratio_to_tier_median(
        df, "Aerial duels per 90"
    )
    out["defensive_duels_won_per_90"] = _product_feature(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )
    out["interceptions_z_within_tier"] = _z_within_tier(
        df, "Interceptions per 90"
    )
    out["shots_blocked_z_within_tier"] = _z_within_tier(
        df, "Shots blocked per 90"
    )
    out["accurate_long_passes_per_90"] = _product_feature(
        df, "Long passes per 90", "Accurate long passes, %"
    )
    out["progressive_runs_ratio_to_tier_median"] = _ratio_to_tier_median(
        df, "Progressive runs per 90"
    )
    out["final_third_entry_pct_rank_within_tier"] = _pct_rank_within_tier(
        df, "Passes to final third per 90"
    )
    out["successful_defensive_actions_z_within_tier"] = _z_within_tier(
        df, "Successful defensive actions per 90"
    )

    return out