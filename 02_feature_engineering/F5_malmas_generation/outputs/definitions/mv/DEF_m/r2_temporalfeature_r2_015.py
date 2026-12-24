def _get_numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get_slot_matrix(df, prefix, slots=(1, 2, 3, 4, 5)):
    cols = []
    for k in slots:
        cols.append(_get_numeric_col(df, f"{prefix}_s{k}").rename(k))
    return pd.concat(cols, axis=1)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def derive_defensive_features(df):
    out = {}

    # Slot matrices
    intercept = _get_slot_matrix(df, "PAdj Interceptions")
    def_actions = _get_slot_matrix(df, "Successful defensive actions per 90")
    duel_won = _get_slot_matrix(df, "Defensive duels won, %")
    mv = _get_slot_matrix(df, "mv_season_end_eur")
    minutes = _get_slot_matrix(df, "minutes")
    long_passes = _get_slot_matrix(df, "Long passes per 90")
    passes = _get_slot_matrix(df, "Passes per 90")
    fouls = _get_slot_matrix(df, "Fouls per 90")

    # 1. interception_share_of_defensive_actions_mean
    valid_ia = intercept.notna() & def_actions.notna() & (def_actions > 0)
    ratio_ia = _safe_divide(intercept, def_actions.where(valid_ia))
    out["interception_share_of_defensive_actions_mean"] = ratio_ia.mean(axis=1, skipna=True)

    # 2. elite_defensive_duel_seasons_count
    elite = (duel_won >= 70).astype("float64").where(duel_won.notna())
    out["elite_defensive_duel_seasons_count"] = elite.sum(axis=1, min_count=1)

    # 3. competitive_standing_index_s1
    club_tier_s1 = _get_numeric_col(df, "club_tier_s1")
    tier_s1 = _get_numeric_col(df, "tier_s1")
    out["competitive_standing_index_s1"] = (
        0.5 * (club_tier_s1 - 1) / 3.0 + 0.5 * (tier_s1 - 1) / 7.0
    )

    # 4. mv_drawdown_from_observed_peak_log
    mv_pos = mv.where(mv > 0)
    mv_peak = mv_pos.max(axis=1)
    mv_s1 = _get_numeric_col(df, "mv_season_end_eur_s1")
    mv_s1_pos = mv_s1.where(mv_s1 > 0)
    ratio_mv = _safe_divide(mv_s1_pos, mv_peak.where(mv_peak > 0))
    out["mv_drawdown_from_observed_peak_log"] = np.log(ratio_mv.where(ratio_mv > 0))

    # 5. minutes_workload_cv_observed
    min_count = minutes.notna().sum(axis=1)
    min_mean = minutes.mean(axis=1)
    min_std = minutes.std(axis=1, ddof=0)
    cv = _safe_divide(min_std, min_mean)
    out["minutes_workload_cv_observed"] = cv.where(min_count >= 2)

    # 6. duel_success_balance_s1
    duel_won_s1 = _get_numeric_col(df, "Defensive duels won, %_s1")
    duel_off_s1 = _get_numeric_col(df, "Offensive duels won, %_s1")
    out["duel_success_balance_s1"] = duel_won_s1 - duel_off_s1

    # 7. long_ball_share_mean
    valid_lb = long_passes.notna() & passes.notna() & (passes > 0)
    ratio_lb = _safe_divide(long_passes.where(valid_lb), passes.where(valid_lb))
    out["long_ball_share_mean"] = ratio_lb.mean(axis=1, skipna=True)

    # 8. fouls_per_successful_def_action_mean
    valid_fd = def_actions.notna() & fouls.notna() & (def_actions > 0)
    ratio_fd = _safe_divide(fouls.where(valid_fd), def_actions.where(valid_fd))
    out["fouls_per_successful_def_action_mean"] = ratio_fd.mean(axis=1, skipna=True)

    # 9. def_duel_win_mean_observed
    out["def_duel_win_mean_observed"] = duel_won.mean(axis=1, skipna=True)

    # 10. injury_burden_ratio_s1
    inj_s1 = _get_numeric_col(df, "inj_days_out_s1")
    min_s1 = _get_numeric_col(df, "minutes_s1")
    total_exposure = min_s1 + inj_s1
    out["injury_burden_ratio_s1"] = _safe_divide(inj_s1, total_exposure)

    return pd.DataFrame(out, index=df.index)