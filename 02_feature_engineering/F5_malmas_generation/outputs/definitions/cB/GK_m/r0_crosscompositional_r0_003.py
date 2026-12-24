def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _has_all_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _numeric_matrix(df, cols):
    return np.column_stack([_numeric_series(df, c).to_numpy() for c in cols])


def _row_slope(x_vals, y_vals, min_points=2):
    mask = ~(np.isnan(x_vals) | np.isnan(y_vals))
    if mask.sum() < min_points:
        return np.nan
    x_sel = x_vals[mask]
    y_sel = y_vals[mask]
    if np.nanmax(x_sel) == np.nanmin(x_sel):
        return np.nan
    return float(np.polyfit(x_sel, y_sel, 1)[0])


def gk_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Mean prevented goals per 90 across observed seasons
    base_1 = [f"Prevented goals per 90_s{k}" for k in range(1, 6)]
    if _has_all_columns(df, base_1):
        mat = _numeric_matrix(df, base_1)
        valid_count = (~np.isnan(mat)).sum(axis=1)
        sums = np.nansum(mat, axis=1)
        mean_vals = np.where(valid_count >= 1, sums / np.maximum(valid_count, 1), np.nan)
        out["gk_prevented_goals_mean_observed"] = mean_vals
    else:
        out["gk_prevented_goals_mean_observed"] = np.nan

    # 2. Save rate trend slope (time t = -k, s1 most recent)
    base_2 = [f"Save rate, %_s{k}" for k in range(1, 6)]
    if _has_all_columns(df, base_2):
        mat = _numeric_matrix(df, base_2)
        t_vals = np.array([-k for k in range(1, 6)], dtype=float)
        out["gk_save_rate_trend_slope"] = [
            _row_slope(t_vals, mat[i], min_points=2) for i in range(mat.shape[0])
        ]
    else:
        out["gk_save_rate_trend_slope"] = np.nan

    # 3. Sweeping propensity per shot faced
    base_3 = ["Shots against per 90_s1", "Exits per 90_s1"]
    if _has_all_columns(df, base_3):
        shots = _numeric_series(df, "Shots against per 90_s1")
        exits = _numeric_series(df, "Exits per 90_s1")
        shots_safe = shots.where(shots != 0)
        out["gk_sweeping_propensity_per_shot_faced"] = exits / shots_safe
    else:
        out["gk_sweeping_propensity_per_shot_faced"] = np.nan

    # 4. Successful long pass volume
    base_4 = ["Long passes per 90_s1", "Accurate long passes, %_s1"]
    if _has_all_columns(df, base_4):
        long_passes = _numeric_series(df, "Long passes per 90_s1")
        accuracy = _numeric_series(df, "Accurate long passes, %_s1")
        out["gk_successful_long_pass_volume"] = long_passes * accuracy / 100.0
    else:
        out["gk_successful_long_pass_volume"] = np.nan

    # 5. Injury days per 1000 minutes over slots where both fields are observed
    minutes_cols = [f"minutes_s{k}" for k in range(1, 6)]
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if _has_all_columns(df, minutes_cols + inj_cols):
        total_inj = pd.Series(0.0, index=df.index)
        total_min = pd.Series(0.0, index=df.index)
        any_valid = pd.Series(False, index=df.index)
        for k in range(1, 6):
            m = _numeric_series(df, f"minutes_s{k}")
            j = _numeric_series(df, f"inj_days_out_s{k}")
            both = m.notna() & j.notna()
            total_inj = total_inj + j.where(both, 0.0)
            total_min = total_min + m.where(both, 0.0)
            any_valid = any_valid | both
        ratio = total_inj / total_min.where(total_min != 0)
        out["gk_injury_days_per_1000_minutes_observed"] = (ratio * 1000.0).where(any_valid)
    else:
        out["gk_injury_days_per_1000_minutes_observed"] = np.nan

    # 6. Tier step up from oldest observed to most recent observed
    tier_cols = [f"tier_s{k}" for k in range(1, 6)]
    if _has_all_columns(df, tier_cols):
        tier_mat = _numeric_matrix(df, tier_cols)
        step_vals = np.full(tier_mat.shape[0], np.nan)
        for i in range(tier_mat.shape[0]):
            row = tier_mat[i]
            observed_k = [k for k in range(5) if not np.isnan(row[k])]
            if len(observed_k) >= 2:
                recent_tier = row[min(observed_k)]
                oldest_tier = row[max(observed_k)]
                step_vals[i] = oldest_tier - recent_tier
        out["gk_tier_step_up_from_oldest_observed"] = step_vals
    else:
        out["gk_tier_step_up_from_oldest_observed"] = np.nan

    # 7. Coefficient of variation of clean sheet rate
    base_7 = [f"clean_sheet_rate_s{k}" for k in range(1, 6)]
    if _has_all_columns(df, base_7):
        mat = _numeric_matrix(df, base_7)
        counts = (~np.isnan(mat)).sum(axis=1)
        with np.errstate(all="ignore"):
            means = np.nanmean(mat, axis=1)
            stds = np.nanstd(mat, axis=1, ddof=0)
            cv = np.where((counts >= 2) & (means != 0), stds / means, np.nan)
        out["gk_clean_sheet_rate_coefficient_of_variation"] = cv
    else:
        out["gk_clean_sheet_rate_coefficient_of_variation"] = np.nan

    # 8. Market value to career peak fee ratio (log1p)
    base_8 = ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1"]
    if _has_all_columns(df, base_8):
        mv = _numeric_series(df, "mv_start_eur_s1")
        fee = _numeric_series(df, "tm_prior_max_fee_eur_s1")
        fee_safe = fee.where(fee != 0)
        ratio = mv / fee_safe
        out["gk_market_value_to_career_peak_fee_ratio"] = np.log1p(ratio)
    else:
        out["gk_market_value_to_career_peak_fee_ratio"] = np.nan

    # 9. Goals conceded excess over xG
    base_9 = ["xG against per 90_s1", "Conceded goals per 90_s1"]
    if _has_all_columns(df, base_9):
        conceded = _numeric_series(df, "Conceded goals per 90_s1")
        xg_against = _numeric_series(df, "xG against per 90_s1")
        out["gk_goals_conceded_excess_over_xg_s1"] = conceded - xg_against
    else:
        out["gk_goals_conceded_excess_over_xg_s1"] = np.nan

    # 10. Save rate slope per year of age
    age_cols = [f"age_s{k}" for k in range(1, 6)]
    if _has_all_columns(df, age_cols + base_2):
        age_mat = _numeric_matrix(df, age_cols)
        save_mat = _numeric_matrix(df, base_2)
        slopes = np.full(age_mat.shape[0], np.nan)
        for i in range(age_mat.shape[0]):
            slopes[i] = _row_slope(age_mat[i], save_mat[i], min_points=2)
        out["gk_save_rate_slope_per_year_of_age"] = slopes
    else:
        out["gk_save_rate_slope_per_year_of_age"] = np.nan

    return out[[
        "gk_prevented_goals_mean_observed",
        "gk_save_rate_trend_slope",
        "gk_sweeping_propensity_per_shot_faced",
        "gk_successful_long_pass_volume",
        "gk_injury_days_per_1000_minutes_observed",
        "gk_tier_step_up_from_oldest_observed",
        "gk_clean_sheet_rate_coefficient_of_variation",
        "gk_market_value_to_career_peak_fee_ratio",
        "gk_goals_conceded_excess_over_xg_s1",
        "gk_save_rate_slope_per_year_of_age",
    ]]