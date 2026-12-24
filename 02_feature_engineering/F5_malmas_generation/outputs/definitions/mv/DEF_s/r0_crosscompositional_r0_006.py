def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator, positive_only=True):
    if positive_only:
        valid_denominator = denominator.where(denominator > 0)
    else:
        valid_denominator = denominator.where(denominator != 0)
    return numerator / valid_denominator


def _safe_log(series):
    return np.log(series.where(series > 0))


def derive_features(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    out = pd.DataFrame(index=df.index)

    mv_season_start = _numeric_series(df, "mv_season_start_eur")
    mv_season_end = _numeric_series(df, "mv_season_end_eur")
    tier = _numeric_series(df, "tier")
    club_tier = _numeric_series(df, "club_tier")
    sda_per90 = _numeric_series(df, "Successful defensive actions per 90")
    aerial_per90 = _numeric_series(df, "Aerial duels per 90")
    aerial_won_pct = _numeric_series(df, "Aerial duels won, %")
    height = _numeric_series(df, "height")
    acc_prog_pct = _numeric_series(df, "Accurate progressive passes, %")
    prog_per90 = _numeric_series(df, "Progressive passes per 90")
    interceptions_per90 = _numeric_series(df, "Interceptions per 90")
    padj_interceptions = _numeric_series(df, "PAdj Interceptions")
    def_duels_won_pct = _numeric_series(df, "Defensive duels won, %")
    def_duels_per90 = _numeric_series(df, "Defensive duels per 90")
    inj_days_out = _numeric_series(df, "inj_days_out")
    minutes = _numeric_series(df, "minutes")
    age = _numeric_series(df, "age")
    sliding_per90 = _numeric_series(df, "Sliding tackles per 90")
    fouls_per90 = _numeric_series(df, "Fouls per 90")

    # 1. Log value per defensive action, tier-adjusted
    raw_value_output = _safe_log(mv_season_end) - _safe_log(sda_per90)
    raw_value_output = raw_value_output.where(
        (mv_season_end > 0) & (sda_per90 > 0)
    )
    tier_mean_value_output = raw_value_output.groupby(tier).transform("mean")
    out["log_value_per_defensive_action_tier_adj"] = (
        raw_value_output - tier_mean_value_output
    )

    # 2. Valuation momentum scaled by league strength
    momentum = np.log(
        (mv_season_end / mv_season_start.where(mv_season_start > 0)).where(
            (mv_season_end > 0) & (mv_season_start > 0)
        )
    )
    out["valuation_momentum_scaled_by_league_strength"] = momentum * (9 - tier)

    # 3. Aerial dominance index
    aerial_dominance = (aerial_won_pct / 100.0) * aerial_per90 * height
    out["aerial_dominance_index"] = aerial_dominance.where(height > 0)

    # 4. Completed progressive passes per 90
    out["completed_progressive_passes_per_90"] = (
        prog_per90 * (acc_prog_pct / 100.0)
    )

    # 5. Interception context ratio
    out["interception_context_ratio"] = _safe_divide(
        interceptions_per90, padj_interceptions, positive_only=True
    )

    # 6. Defensive duel win rate relative to tier peers
    valid_duel_rate = def_duels_won_pct.where(
        def_duels_won_pct.notna()
    )
    tier_mean_duel_rate = valid_duel_rate.groupby(tier).transform("mean")
    duel_deviation = def_duels_won_pct - tier_mean_duel_rate
    out["defensive_duel_win_rate_vs_tier_peers"] = duel_deviation.where(
        def_duels_per90.notna() & (def_duels_per90 != 0)
    )

    # 7. Injury burden per 1000 minutes, scaled by age
    injury_rate = _safe_divide(inj_days_out, minutes, positive_only=True)
    out["injury_burden_per_1000_minutes_at_age"] = injury_rate * 1000.0 * age

    # 8. Sliding tackle share of defensive actions
    out["sliding_tackle_share_of_defensive_actions"] = _safe_divide(
        sliding_per90, sda_per90, positive_only=True
    )

    # 9. Fouls per defensive duel
    out["fouls_per_defensive_duel"] = _safe_divide(
        fouls_per90, def_duels_per90, positive_only=True
    )

    # 10. Defensive output weighted by competitive standing
    out["defensive_output_weighted_by_competitive_standing"] = (
        sda_per90 * ((9 - tier) / 8.0) * ((5 - club_tier) / 4.0)
    )

    return out