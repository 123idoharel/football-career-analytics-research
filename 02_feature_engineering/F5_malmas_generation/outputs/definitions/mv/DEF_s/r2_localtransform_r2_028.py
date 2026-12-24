_FEATURE_BASE_COLUMNS = {
    "defensive_duels_won_per_90": ["Defensive duels per 90", "Defensive duels won, %"],
    "completed_forward_passes_per_90": ["Forward passes per 90", "Accurate forward passes, %"],
    "minutes_per_available_day": ["minutes", "inj_days_out"],
    "aerial_win_pct_pct_rank_within_tier": ["Aerial duels won, %", "tier"],
    "progressive_passes_z_within_tier": ["Progressive passes per 90", "tier"],
    "pass_accuracy_z_within_tier": ["Accurate passes, %", "tier"],
    "fouls_drawn_to_committed_ratio": ["Fouls suffered per 90", "Fouls per 90"],
    "high_def_duel_win_tier_top5pct_tag": ["Defensive duels won, %", "tier"],
}


def _build_column_map(df):
    exact = {}
    lowered = {}
    for col in df.columns:
        exact.setdefault(col, col)
        key = str(col).strip().lower()
        lowered.setdefault(key, col)
    return exact, lowered


def _resolve(name, exact, lowered):
    if name in exact:
        return exact[name]
    return lowered.get(str(name).strip().lower())


def _to_numeric(series):
    return pd.to_numeric(series, errors="coerce").astype(float)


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
    exact, lowered = _build_column_map(df)
    out = pd.DataFrame(index=df.index)

    def _get(name):
        col = _resolve(name, exact, lowered)
        if col is None:
            return None
        return _to_numeric(df[col])

    def _get_tier():
        col = _resolve("tier", exact, lowered)
        if col is None:
            return None
        return df[col]

    tier = _get_tier()

    for feature_name, base_cols in _FEATURE_BASE_COLUMNS.items():
        resolved = [_resolve(c, exact, lowered) for c in base_cols]
        if any(r is None for r in resolved):
            out[feature_name] = np.nan
            continue

        if feature_name == "defensive_duels_won_per_90":
            a = _get("Defensive duels per 90")
            b = _get("Defensive duels won, %")
            out[feature_name] = a * b / 100

        elif feature_name == "completed_forward_passes_per_90":
            a = _get("Forward passes per 90")
            b = _get("Accurate forward passes, %")
            out[feature_name] = a * b / 100

        elif feature_name == "minutes_per_available_day":
            minutes = _get("minutes")
            inj = _get("inj_days_out")
            available = 365 - inj
            valid = available.notna() & (available > 0) & minutes.notna()
            out[feature_name] = _safe_divide(minutes, available, valid)

        elif feature_name == "aerial_win_pct_pct_rank_within_tier":
            values = _get("Aerial duels won, %")
            out[feature_name] = _within_tier_pct_rank(values, tier)

        elif feature_name == "progressive_passes_z_within_tier":
            values = _get("Progressive passes per 90")
            out[feature_name] = _within_tier_z(values, tier)

        elif feature_name == "pass_accuracy_z_within_tier":
            values = _get("Accurate passes, %")
            out[feature_name] = _within_tier_z(values, tier)

        elif feature_name == "fouls_drawn_to_committed_ratio":
            suffered = _get("Fouls suffered per 90")
            committed = _get("Fouls per 90")
            valid = committed.notna() & (committed > 0) & suffered.notna()
            out[feature_name] = _safe_divide(suffered, committed, valid)

        elif feature_name == "high_def_duel_win_tier_top5pct_tag":
            values = _get("Defensive duels won, %")
            out[feature_name] = _within_tier_top5_flag(values, tier)

    return out.astype(float)