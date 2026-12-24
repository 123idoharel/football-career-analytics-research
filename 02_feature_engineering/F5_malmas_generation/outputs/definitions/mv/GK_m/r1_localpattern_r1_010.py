def _safe_numeric_column(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _club_tier_movement_s1_vs_s2(df):
    tier_s1 = _safe_numeric_column(df, "club_tier_s1")
    tier_s2 = _safe_numeric_column(df, "club_tier_s2")
    return tier_s2 - tier_s1


def _top_tier_minutes_share_observed(df):
    tiers = [_safe_numeric_column(df, f"tier_s{k}") for k in range(1, 6)]
    minutes = [_safe_numeric_column(df, f"minutes_s{k}") for k in range(1, 6)]

    numerator = pd.Series(0.0, index=df.index)
    denominator = pd.Series(0.0, index=df.index)
    for tier, mins in zip(tiers, minutes):
        observed = mins.notna() & (mins > 0)
        top = observed & tier.notna() & (tier <= 2)
        denominator = denominator + mins.where(observed, 0.0)
        numerator = numerator + mins.where(top, 0.0)

    safe_denominator = denominator.where(denominator > 0)
    return numerator / safe_denominator


def _goals_conceded_minus_xg_against_s1(df):
    conceded = _safe_numeric_column(df, "Conceded goals per 90_s1")
    xg_against = _safe_numeric_column(df, "xG against per 90_s1")
    return conceded - xg_against


def _clean_sheet_rate_matches_weighted_observed(df):
    rates = [_safe_numeric_column(df, f"clean_sheet_rate_s{k}") for k in range(1, 6)]
    matches = [_safe_numeric_column(df, f"matches_s{k}") for k in range(1, 6)]

    numerator = pd.Series(0.0, index=df.index)
    denominator = pd.Series(0.0, index=df.index)
    for rate, m in zip(rates, matches):
        qualifies = rate.notna() & m.notna() & (m > 0)
        numerator = numerator + (rate * m).where(qualifies, 0.0)
        denominator = denominator + m.where(qualifies, 0.0)

    safe_denominator = denominator.where(denominator > 0)
    return numerator / safe_denominator


def _passes_per_90_trend_observed(df):
    passes = [_safe_numeric_column(df, f"Passes per 90_s{k}") for k in range(1, 6)]
    p1 = passes[0]

    old_value = pd.Series(np.nan, index=df.index, dtype=float)
    old_slot = pd.Series(np.nan, index=df.index, dtype=float)
    for k in range(2, 6):
        series_k = passes[k - 1]
        mask = series_k.notna()
        old_value = series_k.where(mask, old_value)
        old_slot = pd.Series(
            np.where(mask, float(k), old_slot.values), index=df.index, dtype=float
        )

    valid = p1.notna() & old_slot.notna()
    divisor = (old_slot - 1).clip(lower=1).where(valid)
    trend = (p1 - old_value) / divisor
    return trend.where(valid)


def _log_market_value_per_minute_s1(df):
    market_value = _safe_numeric_column(df, "mv_season_end_eur_s1")
    minutes = _safe_numeric_column(df, "minutes_s1")

    ok = market_value.notna() & minutes.notna() & (market_value > 0) & (minutes > 0)
    safe_value = market_value.where(ok)
    safe_minutes = minutes.where(ok)
    return np.log(safe_value) - np.log(safe_minutes)


def _career_moves_per_year_since_17(df):
    moves = _safe_numeric_column(df, "tm_prior_move_count_s1")
    age = _safe_numeric_column(df, "age_s1")

    denominator = (age - 17).clip(lower=1)
    result = moves / denominator
    return result.where(moves.notna() & age.notna())


def build_derived_features(df):
    result = pd.DataFrame(
        {
            "club_tier_movement_s1_vs_s2": _club_tier_movement_s1_vs_s2(df),
            "top_tier_minutes_share_observed": _top_tier_minutes_share_observed(df),
            "goals_conceded_minus_xg_against_s1": _goals_conceded_minus_xg_against_s1(df),
            "clean_sheet_rate_matches_weighted_observed": _clean_sheet_rate_matches_weighted_observed(df),
            "passes_per_90_trend_observed": _passes_per_90_trend_observed(df),
            "log_market_value_per_minute_s1": _log_market_value_per_minute_s1(df),
            "career_moves_per_year_since_17": _career_moves_per_year_since_17(df),
        },
        index=df.index,
    )
    return result