def _get_numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _get_tier_column(df):
    if "tier" in df.columns:
        return df["tier"].to_numpy()
    return np.full(len(df), np.nan, dtype=object)


def _safe_divide(numerator, denominator, valid_mask):
    out = np.full(len(numerator), np.nan, dtype=float)
    mask = (
        valid_mask
        & np.isfinite(numerator)
        & np.isfinite(denominator)
        & (denominator != 0)
    )
    out[mask] = numerator[mask] / denominator[mask]
    return out


def _within_tier_percentile(values, tiers):
    s = pd.Series(values, dtype=float)
    g = pd.Series(tiers, dtype=object)
    ranked = s.groupby(g).rank(pct=True)
    return ranked.to_numpy(dtype=float)


def derive_features(df):
    n = len(df)
    tier = _get_tier_column(df)

    mv_end = _get_numeric_column(df, "mv_end_eur")
    mv_start = _get_numeric_column(df, "mv_start_eur")
    xg90 = _get_numeric_column(df, "xG per 90")
    xa90 = _get_numeric_column(df, "xA per 90")
    goals90 = _get_numeric_column(df, "Goals per 90")
    shots90 = _get_numeric_column(df, "Shots per 90")
    aerial90 = _get_numeric_column(df, "Aerial duels per 90")
    aerial_pct = _get_numeric_column(df, "Aerial duels won, %")
    touches_box90 = _get_numeric_column(df, "Touches in box per 90")
    minutes = _get_numeric_column(df, "minutes")
    matches = _get_numeric_column(df, "matches")
    inj_days = _get_numeric_column(df, "inj_days_out")
    inj_count = _get_numeric_column(df, "inj_count")

    out = {}

    # 1. Log valuation momentum
    valid = (mv_end > 0) & (mv_start > 0)
    momentum = np.full(n, np.nan, dtype=float)
    mask = valid & np.isfinite(mv_end) & np.isfinite(mv_start)
    momentum[mask] = np.log(mv_end[mask] / mv_start[mask])
    out["log_valuation_momentum"] = momentum

    # 2. xG percentile within tier
    out["xg_percentile_within_tier"] = _within_tier_percentile(xg90, tier)

    # 3. Finishing over expectation
    finishing = np.full(n, np.nan, dtype=float)
    mask = np.isfinite(goals90) & np.isfinite(xg90)
    finishing[mask] = goals90[mask] - xg90[mask]
    out["finishing_over_expectation"] = finishing

    # 4. Average shot quality
    out["average_shot_quality"] = _safe_divide(
        xg90, shots90, shots90 > 0
    )

    # 5. Expected goal involvement per 90
    involvement = np.full(n, np.nan, dtype=float)
    mask = np.isfinite(xg90) & np.isfinite(xa90)
    involvement[mask] = xg90[mask] + xa90[mask]
    out["expected_goal_involvement_per90"] = involvement

    # 6. Aerial wins per 90
    aerial_wins = np.full(n, np.nan, dtype=float)
    mask = np.isfinite(aerial90) & np.isfinite(aerial_pct)
    aerial_wins[mask] = aerial90[mask] * (aerial_pct[mask] / 100.0)
    out["aerial_wins_per90"] = aerial_wins

    # 7. Box touch to shot ratio
    out["box_touch_to_shot_ratio"] = _safe_divide(
        shots90, touches_box90, touches_box90 > 0
    )

    # 8. Minutes per appearance
    out["minutes_per_appearance"] = _safe_divide(
        minutes, matches, matches > 0
    )

    # 9. Average injury spell days
    out["avg_injury_spell_days"] = _safe_divide(
        inj_days, inj_count, inj_count > 0
    )

    # 10. Valuation percentile within tier (log1p of season-start value)
    log_start = np.full(n, np.nan, dtype=float)
    mask = (mv_start >= 0) & np.isfinite(mv_start)
    log_start[mask] = np.log1p(mv_start[mask])
    out["valuation_percentile_within_tier"] = _within_tier_percentile(
        log_start, tier
    )

    return pd.DataFrame(out, index=df.index)