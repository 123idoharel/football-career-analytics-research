def _norm_name(name):
    return str(name).strip().lower().replace(" ", "").replace(",", "")


def _resolve_col(df, col):
    if col in df.columns:
        return col
    target = _norm_name(col)
    for c in df.columns:
        if _norm_name(c) == target:
            return c
    return None


def _numeric_series(df, col):
    resolved = _resolve_col(df, col)
    if resolved is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[resolved], errors="coerce").astype("float64")


def _group_key(df, col):
    resolved = _resolve_col(df, col)
    if resolved is None:
        return pd.Series(np.nan, index=df.index)
    return df[resolved]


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
    tier = _group_key(df, "tier")
    mv = _numeric_series(df, "mv_season_end_eur")
    minutes = _numeric_series(df, "minutes")
    age = _numeric_series(df, "age")

    valid_vm = (mv > 0) & (minutes > 0)
    log_vpm = pd.Series(np.nan, index=df.index, dtype="float64")
    log_vpm.loc[valid_vm] = np.log(mv[valid_vm]) - np.log(minutes[valid_vm])

    out = pd.DataFrame(index=df.index)
    out["log_value_per_minute_tier_z"] = _group_zscore(log_vpm, tier)
    out["age_z_within_tier"] = _group_zscore(age, tier)
    out["progressive_passes_z_within_tier"] = _group_zscore(
        _numeric_series(df, "Progressive passes per 90"), tier)
    out["pass_length_z_within_tier"] = _group_zscore(
        _numeric_series(df, "Average pass length, m"), tier)
    out["deep_cross_share_of_crosses"] = _ratio(
        _numeric_series(df, "Deep completed crosses per 90"),
        _numeric_series(df, "Crosses per 90"))
    out["sliding_tackle_share_of_defensive_actions"] = _ratio(
        _numeric_series(df, "Sliding tackles per 90"),
        _numeric_series(df, "Successful defensive actions per 90"))
    out["long_pass_share_of_passes"] = _ratio(
        _numeric_series(df, "Long passes per 90"),
        _numeric_series(df, "Passes per 90"))
    out["fouls_drawn_to_committed_ratio"] = _ratio(
        _numeric_series(df, "Fouls suffered per 90"),
        _numeric_series(df, "Fouls per 90"))

    return out