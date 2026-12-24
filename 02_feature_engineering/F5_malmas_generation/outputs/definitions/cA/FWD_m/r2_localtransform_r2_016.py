def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _completed_passes_to_box_per90_s1(df):
    passes = _get_numeric(df, "Passes to penalty area per 90_s1")
    accuracy = _get_numeric(df, "Accurate passes to penalty area, %_s1")
    if passes is None or accuracy is None:
        return _nan_series(df)
    return passes * (accuracy / 100.0)


def _progressive_run_share_of_dribbles_s1(df):
    progressive = _get_numeric(df, "Progressive runs per 90_s1")
    dribbles = _get_numeric(df, "Dribbles per 90_s1")
    if progressive is None or dribbles is None:
        return _nan_series(df)
    return progressive / (dribbles + 1e-6)


def _head_goal_share_mean_observed(df):
    ratios = []
    for k in range(1, 6):
        head = _get_numeric(df, f"Head goals per 90_s{k}")
        goals = _get_numeric(df, f"Goals per 90_s{k}")
        if head is None or goals is None:
            continue
        valid_goals = goals.where(goals > 0)
        ratios.append(head / valid_goals)
    if not ratios:
        return _nan_series(df)
    return pd.concat(ratios, axis=1).mean(axis=1, skipna=True)


def _non_penalty_goal_share_s1(df):
    non_pen = _get_numeric(df, "Non-penalty goals per 90_s1")
    goals = _get_numeric(df, "Goals per 90_s1")
    if non_pen is None or goals is None:
        return _nan_series(df)
    return non_pen / (goals + 1e-6)


def _defensive_duel_share_s1(df):
    defensive = _get_numeric(df, "Defensive duels per 90_s1")
    duels = _get_numeric(df, "Duels per 90_s1")
    if defensive is None or duels is None:
        return _nan_series(df)
    return defensive / (duels + 1e-6)


def _career_move_rate_per_year_s1(df):
    moves = _get_numeric(df, "tm_prior_move_count_s1")
    age = _get_numeric(df, "age_s1")
    if moves is None or age is None:
        return _nan_series(df)
    years = age - 16
    valid_years = years.where(years > 0)
    return moves / valid_years


def _injury_days_per_1000_minutes_mean_observed(df):
    ratios = []
    for k in range(1, 6):
        inj = _get_numeric(df, f"inj_days_out_s{k}")
        minutes = _get_numeric(df, f"minutes_s{k}")
        if inj is None or minutes is None:
            continue
        valid_minutes = minutes.where(minutes > 0)
        ratios.append((inj / valid_minutes) * 1000.0)
    if not ratios:
        return _nan_series(df)
    return pd.concat(ratios, axis=1).mean(axis=1, skipna=True)


def _in_season_valuation_log_growth_s1(df):
    start = _get_numeric(df, "mv_start_eur_s1")
    end = _get_numeric(df, "mv_end_eur_s1")
    if start is None or end is None:
        return _nan_series(df)
    valid = (start > 0) & (end > 0)
    start_v = start.where(valid)
    end_v = end.where(valid)
    ratio = end_v / start_v
    return np.log(ratio)


def _expected_assist_per_shot_s1(df):
    xa = _get_numeric(df, "xA per 90_s1")
    shots = _get_numeric(df, "Shots per 90_s1")
    if xa is None or shots is None:
        return _nan_series(df)
    return xa / (shots + 1e-6)


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["completed_passes_to_box_per90_s1"] = _completed_passes_to_box_per90_s1(df)
    result["progressive_run_share_of_dribbles_s1"] = _progressive_run_share_of_dribbles_s1(df)
    result["head_goal_share_mean_observed"] = _head_goal_share_mean_observed(df)
    result["non_penalty_goal_share_s1"] = _non_penalty_goal_share_s1(df)
    result["defensive_duel_share_s1"] = _defensive_duel_share_s1(df)
    result["career_move_rate_per_year_s1"] = _career_move_rate_per_year_s1(df)
    result["injury_days_per_1000_minutes_mean_observed"] = _injury_days_per_1000_minutes_mean_observed(df)
    result["in_season_valuation_log_growth_s1"] = _in_season_valuation_log_growth_s1(df)
    result["expected_assist_per_shot_s1"] = _expected_assist_per_shot_s1(df)
    return result