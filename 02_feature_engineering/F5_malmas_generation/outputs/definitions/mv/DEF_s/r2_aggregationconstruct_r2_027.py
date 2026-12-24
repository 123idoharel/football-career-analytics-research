def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: {col}")
    return pd.to_numeric(df[col], errors="coerce")


def _group_zscore(values, groups):
    values = pd.Series(values, index=groups.index, dtype="float64")
    grp = values.groupby(groups)
    mean = grp.transform("mean")
    std = grp.transform("std")
    z = (values - mean) / std
    invalid = values.isna() | std.isna() | (std == 0)
    return z.where(~invalid, np.nan)


def _ratio(numer, denom):
    numer = pd.Series(numer)
    denom = pd.Series(denom)
    out = pd.Series(np.nan, index=numer.index, dtype="float64")
    mask = denom.notna() & (denom > 0) & numer.notna()
    out.loc[mask] = numer[mask] / denom[mask]
    return out


def derive_features(df):
    required = [
        "tier", "mv_season_end_eur", "minutes", "age",
        "Progressive passes per 90", "Average pass length, m",
        "Deep completed crosses per 90", "Crosses per 90",
        "Sliding tackles per 90", "Successful defensive actions per 90",
        "Long passes per 90", "Passes per 90",
        "Fouls suffered per 90", "Fouls per 90",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Required base columns missing: {missing}")

    tier = df["tier"]
    mv = _safe_col(df, "mv_season_end_eur")
    minutes = _safe_col(df, "minutes")
    age = _safe_col(df, "age")

    valid_vm = (mv > 0) & (minutes > 0)
    log_vpm = pd.Series(np.nan, index=df.index, dtype="float64")
    log_vpm.loc[valid_vm] = np.log(mv[valid_vm]) - np.log(minutes[valid_vm])

    out = pd.DataFrame(index=df.index)
    out["log_value_per_minute_tier_z"] = _group_zscore(log_vpm, tier)
    out["age_z_within_tier"] = _group_zscore(age, tier)
    out["progressive_passes_z_within_tier"] = _group_zscore(
        _safe_col(df, "Progressive passes per 90"), tier)
    out["pass_length_z_within_tier"] = _group_zscore(
        _safe_col(df, "Average pass length, m"), tier)
    out["deep_cross_share_of_crosses"] = _ratio(
        _safe_col(df, "Deep completed crosses per 90"),
        _safe_col(df, "Crosses per 90"))
    out["sliding_tackle_share_of_defensive_actions"] = _ratio(
        _safe_col(df, "Sliding tackles per 90"),
        _safe_col(df, "Successful defensive actions per 90"))
    out["long_pass_share_of_passes"] = _ratio(
        _safe_col(df, "Long passes per 90"),
        _safe_col(df, "Passes per 90"))
    out["fouls_drawn_to_committed_ratio"] = _ratio(
        _safe_col(df, "Fouls suffered per 90"),
        _safe_col(df, "Fouls per 90"))

    return out