def _get_numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _positive_only(series):
    return series.where(series > 0)


def _safe_log(series):
    return np.log(_positive_only(series))


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. defensive_output_tier_adjusted_s1
    sda_s1 = _get_numeric_series(df, "Successful defensive actions per 90_s1")
    tier_s1 = _get_numeric_series(df, "tier_s1")
    out["defensive_output_tier_adjusted_s1"] = sda_s1 * tier_s1

    # 2. aerial_duels_won_per_90_s1
    aerial_p90 = _get_numeric_series(df, "Aerial duels per 90_s1")
    aerial_pct = _get_numeric_series(df, "Aerial duels won, %_s1")
    out["aerial_duels_won_per_90_s1"] = aerial_p90 * aerial_pct / 100.0

    # 3. anticipation_vs_confrontation_ratio_s1
    interceptions = _get_numeric_series(df, "Interceptions per 90_s1")
    def_duels = _get_numeric_series(df, "Defensive duels per 90_s1")
    out["anticipation_vs_confrontation_ratio_s1"] = _safe_divide(
        interceptions, interceptions + def_duels
    )

    # 4. market_value_vs_career_peak_log_s1
    mv_s1 = _get_numeric_series(df, "mv_start_eur_s1")
    peak_fee = _get_numeric_series(df, "tm_prior_max_fee_eur_s1")
    out["market_value_vs_career_peak_log_s1"] = _safe_log(mv_s1) - _safe_log(peak_fee)

    # 5. minutes_per_appearance_s1
    minutes = _get_numeric_series(df, "minutes_s1")
    matches = _get_numeric_series(df, "matches_s1")
    out["minutes_per_appearance_s1"] = _safe_divide(minutes, matches)

    # 6. build_out_to_defensive_balance_s1
    prog_pass = _get_numeric_series(df, "Progressive passes per 90_s1")
    sda_den = _get_numeric_series(df, "Successful defensive actions per 90_s1")
    out["build_out_to_defensive_balance_s1"] = _safe_divide(
        prog_pass, prog_pass + sda_den
    )

    # 7. defensive_duel_win_log_change_s1_vs_s2
    dd_s1 = _get_numeric_series(df, "Defensive duels won, %_s1")
    dd_s2 = _get_numeric_series(df, "Defensive duels won, %_s2")
    out["defensive_duel_win_log_change_s1_vs_s2"] = _safe_log(dd_s1) - _safe_log(dd_s2)

    # 8. valuation_growth_per_league_step
    tier_s2 = _get_numeric_series(df, "tier_s2")
    mv_s2 = _get_numeric_series(df, "mv_start_eur_s2")
    log_growth = _safe_log(mv_s1) - _safe_log(mv_s2)
    tier_direction = np.sign(tier_s2 - tier_s1)
    out["valuation_growth_per_league_step"] = log_growth * tier_direction

    # 9. ground_duel_win_mean_observed
    slot_cols = [f"Defensive duels won, %_s{i}" for i in range(1, 6)]
    slot_frame = pd.DataFrame(
        {c: _get_numeric_series(df, c) for c in slot_cols}, index=df.index
    )
    out["ground_duel_win_mean_observed"] = slot_frame.mean(axis=1, skipna=True)

    return out