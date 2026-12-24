def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _effective_volume(df, volume_col, pct_col):
    if not _has_columns(df, [volume_col, pct_col]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    volume = pd.to_numeric(df[volume_col], errors="coerce")
    pct = pd.to_numeric(df[pct_col], errors="coerce")
    return volume * (pct / 100.0)


def _z_or_nan(s):
    nan_series = pd.Series(np.nan, index=s.index, dtype="float64")
    if s.count() < 2:
        return nan_series
    std = s.std()
    if pd.isna(std) or std == 0:
        return nan_series
    return (s - s.mean()) / std


def _group_z_within(df, group_col, value_col):
    if not _has_columns(df, [group_col, value_col]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    values = pd.to_numeric(df[value_col], errors="coerce")
    keys = df[group_col]
    result = values.groupby(keys).transform(_z_or_nan)
    return result.reindex(df.index).astype("float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["aerial_duels_won_per_90_effective_volume"] = _effective_volume(
        df, "Aerial duels per 90", "Aerial duels won, %"
    )

    out["defensive_duels_won_per_90_effective_volume"] = _effective_volume(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    out["successful_defensive_actions_z_within_tier"] = _group_z_within(
        df, "tier", "Successful defensive actions per 90"
    )

    out["pass_accuracy_z_within_club_tier"] = _group_z_within(
        df, "club_tier", "Accurate passes, %"
    )

    out["offensive_duels_won_per_90_effective_volume"] = _effective_volume(
        df, "Offensive duels per 90", "Offensive duels won, %"
    )

    out["successful_dribbles_per_90_effective_volume"] = _effective_volume(
        df, "Dribbles per 90", "Successful dribbles, %"
    )

    return out