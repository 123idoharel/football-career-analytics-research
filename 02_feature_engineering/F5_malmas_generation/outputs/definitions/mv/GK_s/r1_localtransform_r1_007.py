def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: {col}")
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den):
    den = den.where(den != 0)
    return num / den


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    aerial_per_90 = _safe_col(df, "Aerial duels per 90")
    aerial_win_pct = _safe_col(df, "Aerial duels won, %")
    out["aerial_wins_per_90"] = aerial_per_90 * aerial_win_pct / 100

    long_per_90 = _safe_col(df, "Long passes per 90")
    avg_long_len = _safe_col(df, "Average long pass length, m")
    out["long_pass_distance_per_90"] = long_per_90 * avg_long_len

    passes_per_90 = _safe_col(df, "Passes per 90")
    out["long_pass_share"] = _safe_ratio(long_per_90, passes_per_90)

    inj_count = _safe_col(df, "inj_count")
    matches = _safe_col(df, "matches")
    out["injury_spells_per_appearance"] = _safe_ratio(inj_count, matches)

    shots_against = _safe_col(df, "Shots against per 90")
    if "tier" not in df.columns:
        raise KeyError("Required base column missing: tier")
    tier = df["tier"]
    tier_median = shots_against.groupby(tier).transform("median")
    deviation = shots_against - tier_median
    out["shot_workload_tier_deviation"] = deviation.where(tier.notna())

    forward_per_90 = _safe_col(df, "Forward passes per 90")
    out["forward_pass_share"] = _safe_ratio(forward_per_90, passes_per_90)

    return out