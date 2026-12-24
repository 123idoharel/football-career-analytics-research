def _get_numeric_column(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _positive_denominator(series):
    return series.where(series > 0)


def _defensive_duel_slope_row(values):
    observed_x = []
    observed_y = []
    for k, value in enumerate(values, start=1):
        if pd.notna(value):
            observed_x.append(-k)
            observed_y.append(float(value))
    if len(observed_x) < 2:
        return np.nan
    coefficients = np.polyfit(np.asarray(observed_x, dtype=float), np.asarray(observed_y, dtype=float), 1)
    return float(coefficients[0])


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    goals_s1 = _get_numeric_column(df, "Goals per 90_s1")
    non_penalty_goals_s1 = _get_numeric_column(df, "Non-penalty goals per 90_s1")
    result["penalty_goal_share_s1"] = (goals_s1 - non_penalty_goals_s1) / _positive_denominator(goals_s1)

    paid_transfers = _get_numeric_column(df, "tm_prior_paid_transfer_count_s1")
    move_count = _get_numeric_column(df, "tm_prior_move_count_s1")
    result["paid_transfer_share_of_career_moves_s1"] = paid_transfers / _positive_denominator(move_count)

    tier_s1 = _get_numeric_column(df, "tier_s1")
    tier_s2 = _get_numeric_column(df, "tier_s2")
    result["tier_move_upward_s2_to_s1"] = tier_s2 - tier_s1

    duel_columns = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    duel_frame = pd.DataFrame(
        {name: _get_numeric_column(df, name) for name in duel_columns},
        index=df.index,
    )
    result["defensive_duel_win_trend_slope"] = [
        _defensive_duel_slope_row(row) for row in duel_frame.to_numpy(dtype="float64")
    ]
    result["defensive_duel_win_trend_slope"] = result["defensive_duel_win_trend_slope"].astype("float64")

    long_received = _get_numeric_column(df, "Received long passes per 90_s1")
    received = _get_numeric_column(df, "Received passes per 90_s1")
    result["received_long_pass_share_s1"] = long_received / _positive_denominator(received)

    max_injury_days = _get_numeric_column(df, "inj_max_days_s1")
    injury_days_out = _get_numeric_column(df, "inj_days_out_s1")
    result["injury_spell_concentration_s1"] = max_injury_days / _positive_denominator(injury_days_out)

    defensive_actions = _get_numeric_column(df, "Successful defensive actions per 90_s1")
    attacking_actions = _get_numeric_column(df, "Successful attacking actions per 90_s1")
    result["defensive_to_attacking_action_ratio_s1"] = defensive_actions / _positive_denominator(attacking_actions)

    crosses_to_box = _get_numeric_column(df, "Crosses to goalie box per 90_s1")
    crosses = _get_numeric_column(df, "Crosses per 90_s1")
    result["cross_to_goalie_box_share_s1"] = crosses_to_box / _positive_denominator(crosses)

    key_passes = _get_numeric_column(df, "Key passes per 90_s1")
    passes_to_penalty_area = _get_numeric_column(df, "Passes to penalty area per 90_s1")
    result["key_pass_per_box_pass_s1"] = key_passes / _positive_denominator(passes_to_penalty_area)

    accurate_long = _get_numeric_column(df, "Accurate long passes, %_s1")
    accurate_short = _get_numeric_column(df, "Accurate short / medium passes, %_s1")
    result["long_pass_accuracy_gap_vs_short_s1"] = accurate_long - accurate_short

    return result