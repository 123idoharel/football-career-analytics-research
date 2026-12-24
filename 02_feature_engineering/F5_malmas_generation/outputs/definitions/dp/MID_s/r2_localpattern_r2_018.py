def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _tier_percentile(df, col, name):
    values = _get_numeric(df, col)
    if values is None or "tier" not in df.columns:
        return _nan_series(df, name)
    valid = values.notna() & df["tier"].notna()
    out = pd.Series(np.nan, index=df.index, name=name, dtype=float)
    if valid.any():
        ranks = values[valid].groupby(df.loc[valid, "tier"]).rank(pct=True)
        out.loc[valid] = ranks.astype(float)
    return out


def _safe_ratio(df, num_col, den_col, name):
    num = _get_numeric(df, num_col)
    den = _get_numeric(df, den_col)
    if num is None or den is None:
        return _nan_series(df, name)
    valid = num.notna() & den.notna() & (den > 0)
    out = pd.Series(np.nan, index=df.index, name=name, dtype=float)
    out.loc[valid] = num[valid] / den[valid]
    return out


def _elite_flag(df, col, name, quantile=0.95):
    values = _get_numeric(df, col)
    if values is None:
        return _nan_series(df, name)
    non_null = values.dropna()
    out = pd.Series(np.nan, index=df.index, name=name, dtype=float)
    if non_null.empty:
        return out
    threshold = non_null.quantile(quantile)
    valid = values.notna()
    out.loc[valid] = (values[valid] > threshold).astype(float)
    return out


def _threshold_flag(df, col, name, threshold):
    values = _get_numeric(df, col)
    if values is None:
        return _nan_series(df, name)
    out = pd.Series(np.nan, index=df.index, name=name, dtype=float)
    valid = values.notna()
    out.loc[valid] = (values[valid] >= threshold).astype(float)
    return out


def _minutes_per_match(df, name):
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    if minutes is None or matches is None:
        return _nan_series(df, name)
    valid = minutes.notna() & matches.notna() & (matches > 0)
    out = pd.Series(np.nan, index=df.index, name=name, dtype=float)
    out.loc[valid] = minutes[valid] / matches[valid]
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    result["passes_per_90_tier_percentile"] = _tier_percentile(
        df, "Passes per 90", "passes_per_90_tier_percentile"
    )
    result["received_to_distributed_passes_ratio"] = _safe_ratio(
        df, "Received passes per 90", "Passes per 90",
        "received_to_distributed_passes_ratio"
    )
    result["touches_in_box_elite_flag"] = _elite_flag(
        df, "Touches in box per 90", "touches_in_box_elite_flag", quantile=0.95
    )
    result["defensive_actions_tier_percentile"] = _tier_percentile(
        df, "Successful defensive actions per 90", "defensive_actions_tier_percentile"
    )
    result["deep_cross_completion_share"] = _safe_ratio(
        df, "Deep completed crosses per 90", "Crosses per 90",
        "deep_cross_completion_share"
    )
    result["xA_per90_tier_percentile"] = _tier_percentile(
        df, "xA per 90", "xA_per90_tier_percentile"
    )
    result["minutes_per_appearance"] = _minutes_per_match(
        df, "minutes_per_appearance"
    )
    result["long_injury_spell_flag"] = _threshold_flag(
        df, "inj_max_days", "long_injury_spell_flag", threshold=28
    )
    result["forward_pass_share_of_passing"] = _safe_ratio(
        df, "Forward passes per 90", "Passes per 90",
        "forward_pass_share_of_passing"
    )

    return result