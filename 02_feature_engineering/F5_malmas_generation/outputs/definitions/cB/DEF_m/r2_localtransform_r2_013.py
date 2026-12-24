def _get_numeric_column(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _observed_slot_matrix(df, base_name_template, slots=(1, 2, 3, 4, 5)):
    columns = [base_name_template.format(k) for k in slots]
    return pd.concat(
        [_get_numeric_column(df, col).rename(col) for col in columns],
        axis=1,
    )


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. log_prior_max_fee_ceiling_s1
    fee = _get_numeric_column(df, "tm_prior_max_fee_eur_s1")
    clipped_fee = fee.clip(lower=0)
    out["log_prior_max_fee_ceiling_s1"] = np.log1p(clipped_fee).where(fee.notna())

    # 2. defensive_actions_robust_standing_latest
    defensive_s1 = _get_numeric_column(df, "Successful defensive actions per 90_s1")
    p50 = 9.79
    iqr = 10.96 - 8.67
    out["defensive_actions_robust_standing_latest"] = (
        (defensive_s1 - p50) / iqr
    ).where(defensive_s1.notna())

    # 3. severe_injury_season_share
    injury_matrix = _observed_slot_matrix(df, "inj_max_days_s{}")
    injury_observed = injury_matrix.notna()
    injury_flags = (injury_matrix > 105).astype("float64").where(injury_observed)
    injury_count = injury_observed.sum(axis=1).astype("float64")
    injury_sum = injury_flags.sum(axis=1, skipna=True)
    out["severe_injury_season_share"] = (
        injury_sum / injury_count
    ).where(injury_count > 0)

    # 4. ground_minus_aerial_duel_win_gap_s1
    ground_s1 = _get_numeric_column(df, "Defensive duels won, %_s1")
    aerial_s1 = _get_numeric_column(df, "Aerial duels won, %_s1")
    out["ground_minus_aerial_duel_win_gap_s1"] = ground_s1 - aerial_s1

    # 5. defensive_workload_latest_rank_in_career
    workload_matrix = _observed_slot_matrix(df, "Defensive duels per 90_s{}")
    workload_observed = workload_matrix.notna()
    workload_count = workload_observed.sum(axis=1).astype("float64")
    latest_workload = workload_matrix.iloc[:, 0]
    le_latest = workload_matrix.le(latest_workload, axis=0) & workload_observed
    le_count = le_latest.sum(axis=1).astype("float64")
    rank_valid = latest_workload.notna() & (workload_count >= 2)
    out["defensive_workload_latest_rank_in_career"] = (
        le_count / workload_count
    ).where(rank_valid)

    # 6. high_foul_rate_season_share
    foul_matrix = _observed_slot_matrix(df, "Fouls per 90_s{}")
    foul_observed = foul_matrix.notna()
    foul_flags = (foul_matrix > 1.70).astype("float64").where(foul_observed)
    foul_count = foul_observed.sum(axis=1).astype("float64")
    foul_sum = foul_flags.sum(axis=1, skipna=True)
    out["high_foul_rate_season_share"] = (
        foul_sum / foul_count
    ).where(foul_count > 0)

    # 7. interception_elite_season_share
    intercept_matrix = _observed_slot_matrix(df, "Interceptions per 90_s{}")
    intercept_observed = intercept_matrix.notna()
    intercept_flags = (intercept_matrix > 6.99).astype("float64").where(intercept_observed)
    intercept_count = intercept_observed.sum(axis=1).astype("float64")
    intercept_sum = intercept_flags.sum(axis=1, skipna=True)
    out["interception_elite_season_share"] = (
        intercept_sum / intercept_count
    ).where(intercept_count > 0)

    return out