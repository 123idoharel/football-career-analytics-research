def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_series(df):
    if "tier" in df.columns:
        return df["tier"]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _within_tier_z(values, tier):
    grouped = values.groupby(tier)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    valid = values.notna() & std.notna() & (std != 0) & tier.notna()
    z = (values - mean) / std.where(std != 0)
    return z.where(valid)


def _within_tier_pct_rank(values, tier):
    rank = values.groupby(tier).rank(pct=True)
    return rank.where(values.notna() & tier.notna())


def _within_tier_top5_flag(values, tier):
    threshold = values.groupby(tier).transform(lambda s: s.quantile(0.95))
    flag = pd.Series(np.where(values > threshold, 1.0, 0.0), index=values.index)
    valid = values.notna() & threshold.notna() & tier.notna()
    return flag.where(valid)


def derive_features(df):
    tier = _tier_series(df)

    defensive_duels_per_90 = _numeric_column(df, "Defensive duels per 90")
    defensive_duels_won_pct = _numeric_column(df, "Defensive duels won, %")
    forward_passes_per_90 = _numeric_column(df, "Forward passes per 90")
    accurate_forward_pct = _numeric_column(df, "Accurate forward passes, %")
    minutes = _numeric_column(df, "minutes")
    inj_days_out = _numeric_column(df, "inj_days_out")
    aerial_won_pct = _numeric_column(df, "Aerial duels won, %")
    progressive_passes_per_90 = _numeric_column(df, "Progressive passes per 90")
    accurate_passes_pct = _numeric_column(df, "Accurate passes, %")
    fouls_suffered_per_90 = _numeric_column(df, "Fouls suffered per 90")
    fouls_per_90 = _numeric_column(df, "Fouls per 90")

    out = pd.DataFrame(index=df.index)

    out["defensive_duels_won_per_90"] = (
        defensive_duels_per_90 * defensive_duels_won_pct / 100
    )

    out["completed_forward_passes_per_90"] = (
        forward_passes_per_90 * accurate_forward_pct / 100
    )

    available_days = 365 - inj_days_out
    out["minutes_per_available_day"] = (
        minutes / available_days.where(available_days > 0)
    )

    out["aerial_win_pct_pct_rank_within_tier"] = _within_tier_pct_rank(
        aerial_won_pct, tier
    )

    out["progressive_passes_z_within_tier"] = _within_tier_z(
        progressive_passes_per_90, tier
    )

    out["pass_accuracy_z_within_tier"] = _within_tier_z(
        accurate_passes_pct, tier
    )

    out["fouls_drawn_to_committed_ratio"] = (
        fouls_suffered_per_90 / fouls_per_90.where(fouls_per_90 > 0)
    )

    out["high_def_duel_win_tier_top5pct_tag"] = _within_tier_top5_flag(
        defensive_duels_won_pct, tier
    )

    return out.astype(float)