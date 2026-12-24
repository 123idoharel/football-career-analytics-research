def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _numeric_columns(df, cols):
    series = [_numeric_column(df, c) for c in cols]
    if any(s is None for s in series):
        return None
    return series


def _safe_divide(numerator, denominator):
    # Null wherever the denominator is non-positive or missing.
    return numerator / denominator.where(denominator > 0)


def _log_growth_row(mv, ages):
    def is_ok(x):
        return np.isfinite(x)

    if not is_ok(mv[0]) or mv[0] <= 0 or not is_ok(ages[0]):
        return np.nan
    # Slots 2..5 (indices 1..4), most recent observed first in reverse order means oldest is highest k.
    for idx in range(4, 0, -1):
        if is_ok(mv[idx]) and mv[idx] > 0 and is_ok(ages[idx]):
            age_gap = max(ages[0] - ages[idx], 1)
            return (math.log(mv[0]) - math.log(mv[idx])) / age_gap
    return np.nan


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    nan_series = pd.Series(np.nan, index=df.index, dtype=float)

    # 1. mv_log_growth_per_age_year_observed
    mv_cols = [f"mv_season_end_eur_s{k}" for k in range(1, 6)]
    age_cols = [f"age_s{k}" for k in range(1, 6)]
    mv_series = _numeric_columns(df, mv_cols)
    age_series = _numeric_columns(df, age_cols)
    if mv_series is None or age_series is None:
        out["mv_log_growth_per_age_year_observed"] = nan_series
    else:
        mv_arr = pd.concat(mv_series, axis=1).to_numpy(dtype=float)
        age_arr = pd.concat(age_series, axis=1).to_numpy(dtype=float)
        vals = [_log_growth_row(mv_arr[i], age_arr[i]) for i in range(len(df))]
        out["mv_log_growth_per_age_year_observed"] = pd.Series(
            vals, index=df.index, dtype=float
        )

    # 2. paid_transfer_share_prior_moves_s1
    s = _numeric_columns(df, ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"])
    if s is None:
        out["paid_transfer_share_prior_moves_s1"] = nan_series
    else:
        out["paid_transfer_share_prior_moves_s1"] = _safe_divide(s[0], s[1])

    # 3. save_rate_tier_weighted_s1
    s = _numeric_columns(df, ["Save rate, %_s1", "tier_s1"])
    if s is None:
        out["save_rate_tier_weighted_s1"] = nan_series
    else:
        out["save_rate_tier_weighted_s1"] = (s[0] / 100) * (9 - s[1])

    # 4. save_rate_step_up_interaction_s1
    s = _numeric_columns(df, ["Save rate, %_s1", "tier_s2", "tier_s1"])
    if s is None:
        out["save_rate_step_up_interaction_s1"] = nan_series
    else:
        out["save_rate_step_up_interaction_s1"] = (s[0] / 100) * (s[1] - s[2])

    # 5. conceded_minus_xg_against_s1
    s = _numeric_columns(df, ["Conceded goals per 90_s1", "xG against per 90_s1"])
    if s is None:
        out["conceded_minus_xg_against_s1"] = nan_series
    else:
        out["conceded_minus_xg_against_s1"] = s[0] - s[1]

    # 6. build_up_security_s1
    s = _numeric_columns(
        df,
        [
            "Short / medium passes per 90_s1",
            "Passes per 90_s1",
            "Accurate short / medium passes, %_s1",
        ],
    )
    if s is None:
        out["build_up_security_s1"] = nan_series
    else:
        out["build_up_security_s1"] = _safe_divide(s[0], s[1]) * (s[2] / 100)

    # 7. sweeper_distribution_profile_s1
    s = _numeric_columns(
        df,
        [
            "Exits per 90_s1",
            "Accurate long passes, %_s1",
            "Long passes per 90_s1",
        ],
    )
    if s is None:
        out["sweeper_distribution_profile_s1"] = nan_series
    else:
        exits, acc_long, long_passes = s[0], s[1], s[2]
        long_share = _safe_divide(long_passes, long_passes + exits)
        out["sweeper_distribution_profile_s1"] = exits * (acc_long / 100) * long_share

    # 8. injury_days_per_1000_minutes_s1
    s = _numeric_columns(df, ["inj_days_out_s1", "minutes_s1"])
    if s is None:
        out["injury_days_per_1000_minutes_s1"] = nan_series
    else:
        out["injury_days_per_1000_minutes_s1"] = _safe_divide(s[0], s[1] / 1000)

    # 9. prior_moves_per_career_year_s1
    s = _numeric_columns(df, ["tm_prior_move_count_s1", "age_s1"])
    if s is None:
        out["prior_moves_per_career_year_s1"] = nan_series
    else:
        out["prior_moves_per_career_year_s1"] = _safe_divide(s[0], s[1])

    # 10. prevented_goals_per_exit_s1
    s = _numeric_columns(
        df,
        ["Prevented goals per 90_s1", "Exits per 90_s1", "Shots against per 90_s1"],
    )
    if s is None:
        out["prevented_goals_per_exit_s1"] = nan_series
    else:
        out["prevented_goals_per_exit_s1"] = _safe_divide(s[0], s[1])

    return out