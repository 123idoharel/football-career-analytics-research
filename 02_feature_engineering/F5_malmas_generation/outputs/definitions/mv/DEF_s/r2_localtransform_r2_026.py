def _resolve_column(df, name):
    if name in df.columns:
        return name
    target = str(name).strip().lower()
    for col in df.columns:
        if str(col).strip().lower() == target:
            return col
    return None


def _numeric_column(df, name):
    col = _resolve_column(df, name)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _tier_series(df):
    col = _resolve_column(df, "tier")
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=object)
    return df[col]


def _safe_divide(numerator, denominator, valid_mask):
    num = np.asarray(numerator, dtype=float)
    den = np.asarray(denominator, dtype=float)
    mask = np.asarray(valid_mask, dtype=bool) & np.isfinite(num) & np.isfinite(den) & (den != 0)
    out = np.full(num.shape, np.nan, dtype=float)
    out[mask] = num[mask] / den[mask]
    return pd.Series(out, index=numerator.index)


def _within_tier_z(values, tier):
    grouped = values.groupby(tier)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    valid = values.notna() & tier.notna() & std.notna() & (std != 0)
    z = _safe_divide(values - mean, std, valid)
    return z.where(valid)


def _within_tier_pct_rank(values, tier):
    rank = values.groupby(tier).rank(pct=True)
    valid = values.notna() & tier.notna()
    return rank.where(valid)


def _within_tier_top5_flag(values, tier):
    threshold = values.groupby(tier).transform(lambda s: s.quantile(0.95))
    valid = values.notna() & threshold.notna() & tier.notna()
    flag = (values > threshold).astype(float)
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

    out["defensive_duels_won_per_90"] = defensive_duels_per_90 * defensive_duels_won_pct / 100

    out["completed_forward_passes_per_90"] = forward_passes_per_90 * accurate_forward_pct / 100

    available_days = 365 - inj_days_out
    out["minutes_per_available_day"] = _safe_divide(
        minutes, available_days, available_days.notna() & (available_days > 0) & minutes.notna()
    )

    out["aerial_win_pct_pct_rank_within_tier"] = _within_tier_pct_rank(aerial_won_pct, tier)

    out["progressive_passes_z_within_tier"] = _within_tier_z(progressive_passes_per_90, tier)

    out["pass_accuracy_z_within_tier"] = _within_tier_z(accurate_passes_pct, tier)

    out["fouls_drawn_to_committed_ratio"] = _safe_divide(
        fouls_suffered_per_90, fouls_per_90, fouls_per_90.notna() & (fouls_per_90 > 0) & fouls_suffered_per_90.notna()
    )

    out["high_def_duel_win_tier_top5pct_tag"] = _within_tier_top5_flag(defensive_duels_won_pct, tier)

    return out.astype(float)