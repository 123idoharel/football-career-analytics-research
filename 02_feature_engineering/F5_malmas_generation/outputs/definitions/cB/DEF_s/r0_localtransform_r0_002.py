def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _tier_percentile(values, tier):
    if values is None or tier is None:
        return None
    return values.groupby(tier).rank(pct=True, method="average")


def _missing_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    tier = _safe_numeric(df, "tier")
    if tier is None and "tier" in df.columns:
        tier = df["tier"]
    elif tier is None:
        tier = None
    if tier is not None and not isinstance(tier, pd.Series):
        tier = None

    # 1. Defensive duel win % percentile within tier
    def_duel = _safe_numeric(df, "Defensive duels won, %")
    if def_duel is not None and tier is not None:
        out["def_duel_win_pct_tier_percentile"] = _tier_percentile(def_duel, tier)
    else:
        out["def_duel_win_pct_tier_percentile"] = _missing_series(df.index)

    # 2. Valuation vs defensive output gap (tier-relative percentiles)
    mv_start = _safe_numeric(df, "mv_start_eur")
    succ_def = _safe_numeric(df, "Successful defensive actions per 90")
    if mv_start is not None and succ_def is not None and tier is not None:
        mv_pct = _tier_percentile(mv_start, tier)
        def_pct = _tier_percentile(succ_def, tier)
        out["def_valuation_output_gap"] = mv_pct - def_pct
    else:
        out["def_valuation_output_gap"] = _missing_series(df.index)

    # 3. Log trajectory of market value within season
    mv_end = _safe_numeric(df, "mv_end_eur")
    if mv_start is not None and mv_end is not None:
        valid = (mv_start > 0) & (mv_end > 0)
        log_start = np.log(mv_start.where(valid))
        log_end = np.log(mv_end.where(valid))
        out["mv_log_trajectory"] = log_end - log_start
    else:
        out["mv_log_trajectory"] = _missing_series(df.index)

    # 4. Interception share of defensive actions
    interceptions = _safe_numeric(df, "Interceptions per 90")
    if interceptions is not None and succ_def is not None:
        out["interception_share_of_def_actions"] = _safe_divide(interceptions, succ_def)
    else:
        out["interception_share_of_def_actions"] = _missing_series(df.index)

    # 5. Aerial wins per 90, percentile within tier
    aerial_att = _safe_numeric(df, "Aerial duels per 90")
    aerial_pct = _safe_numeric(df, "Aerial duels won, %")
    if aerial_att is not None and aerial_pct is not None and tier is not None:
        aerial_wins = aerial_att * aerial_pct / 100.0
        out["aerial_wins_per_90_tier_percentile"] = _tier_percentile(aerial_wins, tier)
    else:
        out["aerial_wins_per_90_tier_percentile"] = _missing_series(df.index)

    # 6. Injury days per injury spell
    inj_days = _safe_numeric(df, "inj_days_out")
    inj_count = _safe_numeric(df, "inj_count")
    if inj_days is not None and inj_count is not None:
        out["injury_days_per_spell"] = _safe_divide(inj_days, inj_count)
    else:
        out["injury_days_per_spell"] = _missing_series(df.index)

    # 7. Progressive pass share
    prog_pass = _safe_numeric(df, "Progressive passes per 90")
    passes = _safe_numeric(df, "Passes per 90")
    if prog_pass is not None and passes is not None:
        out["progressive_pass_share"] = _safe_divide(prog_pass, passes)
    else:
        out["progressive_pass_share"] = _missing_series(df.index)

    # 8. Minutes per appearance
    minutes = _safe_numeric(df, "minutes")
    matches = _safe_numeric(df, "matches")
    if minutes is not None and matches is not None:
        out["minutes_per_appearance"] = _safe_divide(minutes, matches)
    else:
        out["minutes_per_appearance"] = _missing_series(df.index)

    return out