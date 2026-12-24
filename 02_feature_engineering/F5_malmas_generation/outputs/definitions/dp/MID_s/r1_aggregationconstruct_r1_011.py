def _require_columns(df, columns):
    return all(col in df.columns for col in columns)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def _tier_percentile_rank(values, tier):
    valid = values.notna() & tier.notna()
    return values.where(valid).groupby(tier).rank(pct=True)


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # progressive_passes_pct_within_tier
    name = "progressive_passes_pct_within_tier"
    if _require_columns(df, ["tier", "Progressive passes per 90"]):
        vals = _numeric(df, "Progressive passes per 90")
        out[name] = _tier_percentile_rank(vals, df["tier"])
    else:
        out[name] = _nan_series(df)

    # market_value_momentum_ratio
    name = "market_value_momentum_ratio"
    if _require_columns(df, ["mv_pre_transfer_eur", "mv_season_start_eur"]):
        num = _numeric(df, "mv_pre_transfer_eur")
        den = _numeric(df, "mv_season_start_eur").where(lambda s: s > 0)
        out[name] = num / den
    else:
        out[name] = _nan_series(df)

    # assists_minus_xA_per_90
    name = "assists_minus_xA_per_90"
    if _require_columns(df, ["xA per 90", "Assists per 90"]):
        out[name] = _numeric(df, "Assists per 90") - _numeric(df, "xA per 90")
    else:
        out[name] = _nan_series(df)

    # long_pass_share_of_passes
    name = "long_pass_share_of_passes"
    if _require_columns(df, ["Long passes per 90", "Passes per 90"]):
        num = _numeric(df, "Long passes per 90")
        den = _numeric(df, "Passes per 90").where(lambda s: s > 0)
        out[name] = num / den
    else:
        out[name] = _nan_series(df)

    # progressive_run_share_of_progression
    name = "progressive_run_share_of_progression"
    if _require_columns(df, ["Progressive runs per 90", "Progressive passes per 90"]):
        runs = _numeric(df, "Progressive runs per 90")
        passes = _numeric(df, "Progressive passes per 90")
        den = (runs + passes).where(lambda s: s > 0)
        out[name] = runs / den
    else:
        out[name] = _nan_series(df)

    # fouls_drawn_minus_committed_per_90
    name = "fouls_drawn_minus_committed_per_90"
    if _require_columns(df, ["Fouls suffered per 90", "Fouls per 90"]):
        out[name] = _numeric(df, "Fouls suffered per 90") - _numeric(df, "Fouls per 90")
    else:
        out[name] = _nan_series(df)

    # aerial_duels_won_per_90
    name = "aerial_duels_won_per_90"
    if _require_columns(df, ["Aerial duels per 90", "Aerial duels won, %"]):
        duels = _numeric(df, "Aerial duels per 90")
        won_pct = _numeric(df, "Aerial duels won, %")
        out[name] = duels * (won_pct / 100.0)
    else:
        out[name] = _nan_series(df)

    # box_touches_per_shot
    name = "box_touches_per_shot"
    if _require_columns(df, ["Touches in box per 90", "Shots per 90"]):
        num = _numeric(df, "Touches in box per 90")
        den = _numeric(df, "Shots per 90").where(lambda s: s > 0)
        out[name] = num / den
    else:
        out[name] = _nan_series(df)

    return out