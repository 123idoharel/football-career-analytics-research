def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _pct_rank_within_group(values, groups):
    ranked = values.groupby(groups, dropna=True).rank(pct=True)
    return ranked.reindex(values.index).astype("float64")


def _successful_dribbles_per_90(df):
    cols = ["Dribbles per 90", "Successful dribbles, %"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    dribbles = _to_numeric(df, "Dribbles per 90")
    success = _to_numeric(df, "Successful dribbles, %")
    return dribbles * success / 100.0


def _successful_box_passes_per_90(df):
    cols = ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    passes = _to_numeric(df, "Passes to penalty area per 90")
    accuracy = _to_numeric(df, "Accurate passes to penalty area, %")
    return passes * accuracy / 100.0


def _progressive_action_pct_rank_in_tier(df):
    cols = ["Progressive runs per 90", "Progressive passes per 90", "tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    total = _to_numeric(df, "Progressive runs per 90") + _to_numeric(df, "Progressive passes per 90")
    return _pct_rank_within_group(total, df["tier"])


def _xa_pct_rank_in_tier(df):
    cols = ["xA per 90", "tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    xa = _to_numeric(df, "xA per 90")
    return _pct_rank_within_group(xa, df["tier"])


def _long_pass_share_of_passing(df):
    cols = ["Long passes per 90", "Passes per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    long_passes = _to_numeric(df, "Long passes per 90")
    passes = _to_numeric(df, "Passes per 90")
    share = long_passes / passes.where(passes > 0)
    return share.replace([np.inf, -np.inf], np.nan).astype("float64")


def _aerial_win_pct_rank_in_tier(df):
    cols = ["Aerial duels won, %", "tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    aerial = _to_numeric(df, "Aerial duels won, %")
    return _pct_rank_within_group(aerial, df["tier"])


def _log_key_pass_tier_zscore(df):
    cols = ["Key passes per 90", "tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    key_passes = _to_numeric(df, "Key passes per 90")
    logged = pd.Series(np.log1p(key_passes.clip(lower=-0.999999)), index=df.index, dtype="float64")
    grouped = logged.groupby(df["tier"], dropna=True)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    z = (logged - group_mean) / group_std.where(group_std > 0)
    return z.replace([np.inf, -np.inf], np.nan).astype("float64")


def _interception_pct_rank_in_club_tier(df):
    cols = ["Interceptions per 90", "club_tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    interceptions = _to_numeric(df, "Interceptions per 90")
    return _pct_rank_within_group(interceptions, df["club_tier"])


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["successful_dribbles_per_90"] = _successful_dribbles_per_90(df)
    out["successful_box_passes_per_90"] = _successful_box_passes_per_90(df)
    out["progressive_action_pct_rank_in_tier"] = _progressive_action_pct_rank_in_tier(df)
    out["xa_pct_rank_in_tier"] = _xa_pct_rank_in_tier(df)
    out["long_pass_share_of_passing"] = _long_pass_share_of_passing(df)
    out["aerial_win_pct_rank_in_tier"] = _aerial_win_pct_rank_in_tier(df)
    out["log_key_pass_tier_zscore"] = _log_key_pass_tier_zscore(df)
    out["interception_pct_rank_in_club_tier"] = _interception_pct_rank_in_club_tier(df)
    return out