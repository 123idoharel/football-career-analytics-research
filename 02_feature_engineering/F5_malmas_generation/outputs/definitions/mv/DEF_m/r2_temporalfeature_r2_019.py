_ALLOWED_BASE_COLUMNS = [
    "PAdj Interceptions_s1", "PAdj Interceptions_s2", "PAdj Interceptions_s3",
    "PAdj Interceptions_s4", "PAdj Interceptions_s5",
    "Successful defensive actions per 90_s1", "Successful defensive actions per 90_s2",
    "Successful defensive actions per 90_s3", "Successful defensive actions per 90_s4",
    "Successful defensive actions per 90_s5",
]


def _get_numeric_col(df, name):
    if name in _ALLOWED_BASE_COLUMNS and name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get_slot_matrix(df, prefix, slots=(1, 2, 3, 4, 5)):
    cols = [_get_numeric_col(df, f"{prefix}_s{k}").rename(k) for k in slots]
    return pd.concat(cols, axis=1)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def derive_defensive_features(df):
    out = {}

    intercept = _get_slot_matrix(df, "PAdj Interceptions")
    def_actions = _get_slot_matrix(df, "Successful defensive actions per 90")

    # 1. interception_share_of_defensive_actions_mean (fully computable from base_columns)
    valid_ia = intercept.notna() & def_actions.notna() & (def_actions > 0)
    ratio_ia = _safe_divide(intercept.where(valid_ia), def_actions.where(valid_ia))
    out["interception_share_of_defensive_actions_mean"] = ratio_ia.mean(axis=1, skipna=True)

    # 2. elite_defensive_duel_seasons_count
    # Requires "Defensive duels won, %_sk", which is outside the declared base_columns.
    out["elite_defensive_duel_seasons_count"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 3. competitive_standing_index_s1
    # Requires club_tier_s1 and tier_s1, which are outside the declared base_columns.
    out["competitive_standing_index_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 4. mv_drawdown_from_observed_peak_log
    # Requires mv_season_end_eur_sk, which is outside the declared base_columns.
    out["mv_drawdown_from_observed_peak_log"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 5. minutes_workload_cv_observed
    # Requires minutes_sk, which is outside the declared base_columns.
    out["minutes_workload_cv_observed"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 6. duel_success_balance_s1
    # Requires duels columns, which are outside the declared base_columns.
    out["duel_success_balance_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 7. long_ball_share_mean
    # Requires passing columns, which are outside the declared base_columns.
    out["long_ball_share_mean"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 8. fouls_per_successful_def_action_mean
    # Requires Fouls per 90_sk, which is outside the declared base_columns.
    out["fouls_per_successful_def_action_mean"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 9. def_duel_win_mean_observed
    # Requires Defensive duels won, %_sk, which is outside the declared base_columns.
    out["def_duel_win_mean_observed"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # 10. injury_burden_ratio_s1
    # Requires inj_days_out_s1 and minutes_s1, which are outside the declared base_columns.
    out["injury_burden_ratio_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    return pd.DataFrame(out, index=df.index)