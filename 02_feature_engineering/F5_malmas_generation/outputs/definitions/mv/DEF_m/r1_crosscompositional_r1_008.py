def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(num, den):
    den_safe = den.where(den != 0)
    return num / den_safe


def _log_positive_ratio(num, den):
    mask = (num > 0) & (den > 0)
    ratio = num.where(mask) / den.where(mask)
    return np.log(ratio)


def compute_derived_features(df):
    tm_prior_max_fee_eur_s1 = _numeric_series(df, "tm_prior_max_fee_eur_s1")
    mv_season_end_eur_s1 = _numeric_series(df, "mv_season_end_eur_s1")
    mv_season_start_eur_s1 = _numeric_series(df, "mv_season_start_eur_s1")
    tier_s1 = _numeric_series(df, "tier_s1")
    club_tier_s1 = _numeric_series(df, "club_tier_s1")
    succ_def_actions_p90 = _numeric_series(df, "Successful defensive actions per 90_s1")
    fouls_p90 = _numeric_series(df, "Fouls per 90_s1")
    minutes_s1 = _numeric_series(df, "minutes_s1")
    interceptions_p90 = _numeric_series(df, "Interceptions per 90_s1")
    sliding_tackles_p90 = _numeric_series(df, "Sliding tackles per 90_s1")
    passes_pen_p90 = _numeric_series(df, "Passes to penalty area per 90_s1")
    acc_passes_pen_pct = _numeric_series(df, "Accurate passes to penalty area, %_s1")
    aerial_duels_p90 = _numeric_series(df, "Aerial duels per 90_s1")
    aerial_won_pct = _numeric_series(df, "Aerial duels won, %_s1")
    acc_passes_pct = _numeric_series(df, "Accurate passes, %_s1")
    passes_p90 = _numeric_series(df, "Passes per 90_s1")
    def_duels_won_pct = _numeric_series(df, "Defensive duels won, %_s1")
    off_duels_won_pct = _numeric_series(df, "Offensive duels won, %_s1")
    inj_days_out = _numeric_series(df, "inj_days_out_s1")

    out = pd.DataFrame(index=df.index)

    # 1. log_peak_fee_to_current_mv_ratio
    out["log_peak_fee_to_current_mv_ratio"] = _log_positive_ratio(
        tm_prior_max_fee_eur_s1, mv_season_end_eur_s1
    )

    # 2. competitive_stature_score_s1
    out["competitive_stature_score_s1"] = (
        0.5 * (club_tier_s1 - 1) / 3
        + 0.5 * (tier_s1 - 1) / 7
    )

    # 3. clean_defensive_action_rate_s1
    out["clean_defensive_action_rate_s1"] = _safe_divide(
        succ_def_actions_p90, fouls_p90 + 1
    )

    # 4. tier_weighted_minutes_s1
    out["tier_weighted_minutes_s1"] = minutes_s1 * (9 - tier_s1) / 8

    # 5. anticipation_vs_commitment_share_s1
    out["anticipation_vs_commitment_share_s1"] = _safe_divide(
        interceptions_p90, interceptions_p90 + sliding_tackles_p90
    )

    # 6. successful_box_entry_passes_per90_s1
    out["successful_box_entry_passes_per90_s1"] = (
        passes_pen_p90 * acc_passes_pen_pct / 100
    )

    # 7. aerial_duels_won_per90_s1
    out["aerial_duels_won_per90_s1"] = aerial_duels_p90 * aerial_won_pct / 100

    # 8. completed_passes_per90_s1
    out["completed_passes_per90_s1"] = passes_p90 * acc_passes_pct / 100

    # 9. duel_success_balance_s1
    out["duel_success_balance_s1"] = def_duels_won_pct - off_duels_won_pct

    # 10. valuation_gain_per_injury_day_s1
    inj_denom = inj_days_out + 1
    valid_inj = inj_denom > 0
    log_gain = _log_positive_ratio(mv_season_end_eur_s1, mv_season_start_eur_s1)
    out["valuation_gain_per_injury_day_s1"] = _safe_divide(
        log_gain, inj_denom.where(valid_inj)
    )

    return out