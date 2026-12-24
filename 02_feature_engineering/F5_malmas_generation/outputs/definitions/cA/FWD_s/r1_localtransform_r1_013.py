def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _pct_rank_within_group(df, group_col, value_col, index):
    if group_col not in df.columns or value_col not in df.columns:
        return pd.Series(np.nan, index=index, dtype="float64")
    values = _numeric_series(df, value_col)
    groups = df[group_col]
    temp = pd.DataFrame({"g": groups, "v": values}, index=index)
    ranked = temp.groupby("g", dropna=True)["v"].rank(pct=True)
    return ranked.reindex(index).astype("float64")


def _zscore_within_group(df, group_col, value_col, index):
    if group_col not in df.columns or value_col not in df.columns:
        return pd.Series(np.nan, index=index, dtype="float64")
    values = _numeric_series(df, value_col)
    groups = df[group_col]
    temp = pd.DataFrame({"g": groups, "v": values}, index=index)
    grp = temp.groupby("g", dropna=True)["v"]
    means = grp.transform("mean")
    stds = grp.transform("std")
    z = (temp["v"] - means) / stds
    z = z.where((stds != 0) & stds.notna() & temp["v"].notna())
    return z.reindex(index).astype("float64")


def _log1p_non_negative(df, col, index):
    if col not in df.columns:
        return pd.Series(np.nan, index=index, dtype="float64")
    values = _numeric_series(df, col)
    valid = values.notna() & (values >= 0)
    out = pd.Series(np.nan, index=index, dtype="float64")
    out.loc[valid] = np.log1p(values.loc[valid].astype("float64"))
    return out


def build_derived_features(df):
    index = df.index
    result = pd.DataFrame(index=index)

    result["xa_per90_pct_rank_within_club_tier"] = _pct_rank_within_group(
        df, "club_tier", "xA per 90", index
    )
    result["touches_in_box_pct_rank_within_tier"] = _pct_rank_within_group(
        df, "tier", "Touches in box per 90", index
    )
    result["deep_completions_pct_rank_within_tier"] = _pct_rank_within_group(
        df, "tier", "Deep completions per 90", index
    )
    result["shots_volume_pct_rank_within_tier"] = _pct_rank_within_group(
        df, "tier", "Shots per 90", index
    )
    result["progressive_passes_pct_rank_within_club_tier"] = _pct_rank_within_group(
        df, "club_tier", "Progressive passes per 90", index
    )
    result["smart_passes_zscore_within_tier"] = _zscore_within_group(
        df, "tier", "Smart passes per 90", index
    )
    result["aerial_duels_pct_rank_within_tier"] = _pct_rank_within_group(
        df, "tier", "Aerial duels per 90", index
    )
    result["injury_days_log1p"] = _log1p_non_negative(
        df, "inj_days_out", index
    )

    return result