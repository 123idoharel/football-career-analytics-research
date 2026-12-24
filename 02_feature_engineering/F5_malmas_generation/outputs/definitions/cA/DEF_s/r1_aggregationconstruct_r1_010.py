def _safe_numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _group_z_score(df, group_col, value_col):
    if group_col not in df.columns or value_col not in df.columns:
        return _nan_series(df)
    grp = df[group_col]
    vals = _safe_numeric_column(df, value_col)
    g = vals.groupby(grp)
    mean = g.transform("mean")
    std = g.transform("std")
    std = std.replace(0, np.nan)
    z = (vals - mean) / std
    z = z.replace([np.inf, -np.inf], np.nan)
    return z.astype("float64")


def _group_percentile_rank(df, group_col, value_col, min_count=2):
    if group_col not in df.columns or value_col not in df.columns:
        return _nan_series(df)
    grp = df[group_col]
    vals = _safe_numeric_column(df, value_col)
    g = vals.groupby(grp)
    ranks = g.rank(pct=True)
    counts = g.transform("count")
    ranks = ranks.where(counts >= min_count)
    return ranks.astype("float64")


def _ratio_to_group_median(df, group_col, value_col):
    if group_col not in df.columns or value_col not in df.columns:
        return _nan_series(df)
    grp = df[group_col]
    vals = _safe_numeric_column(df, value_col)
    med = vals.groupby(grp).transform("median")
    med = med.where(np.isfinite(med) & (med != 0))
    ratio = vals / med
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    return ratio.astype("float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["def_duel_win_pct_rank_within_tier"] = _group_percentile_rank(
        df, "tier", "Defensive duels won, %"
    )
    out["interceptions_z_within_club_tier"] = _group_z_score(
        df, "club_tier", "PAdj Interceptions"
    )
    out["aerial_duel_win_z_within_tier"] = _group_z_score(
        df, "tier", "Aerial duels won, %"
    )
    out["def_actions_z_within_club_tier"] = _group_z_score(
        df, "club_tier", "Successful defensive actions per 90"
    )
    out["progressive_pass_accuracy_z_within_tier"] = _group_z_score(
        df, "tier", "Accurate progressive passes, %"
    )
    out["defensive_workload_ratio_to_tier_median"] = _ratio_to_group_median(
        df, "tier", "Defensive duels per 90"
    )
    out["injury_days_out_z_within_tier"] = _group_z_score(
        df, "tier", "inj_days_out"
    )
    out["fouls_committed_z_within_club_tier"] = _group_z_score(
        df, "club_tier", "Fouls per 90"
    )

    return out