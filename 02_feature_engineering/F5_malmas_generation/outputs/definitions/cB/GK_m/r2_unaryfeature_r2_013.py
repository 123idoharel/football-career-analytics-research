def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(numerator, denominator, require_positive_denominator=True):
    num = pd.to_numeric(numerator, errors="coerce").astype(float)
    den = pd.to_numeric(denominator, errors="coerce").astype(float)
    valid = num.notna() & den.notna()
    if require_positive_denominator:
        valid = valid & (den > 0)
    else:
        valid = valid & (den != 0)
    safe_den = den.where(valid, 1.0)
    result = num.where(valid, 0.0) / safe_den
    return result.where(valid, np.nan)


def _safe_log(series):
    s = pd.to_numeric(series, errors="coerce").astype(float)
    valid = s.notna() & (s > 0)
    safe_s = s.where(valid, 1.0)
    values = np.array([math.log(v) for v in safe_s.values], dtype=float)
    return pd.Series(values, index=s.index).where(valid, np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_in_season_log_revaluation_s1
    mv_end = _get_numeric_column(df, "mv_end_eur_s1")
    mv_start = _get_numeric_column(df, "mv_start_eur_s1")
    log_end = _safe_log(mv_end)
    log_start = _safe_log(mv_start)
    out["mv_in_season_log_revaluation_s1"] = log_end - log_start

    # 2. career_moves_per_year_of_age_s1
    moves = _get_numeric_column(df, "tm_prior_move_count_s1")
    age = _get_numeric_column(df, "age_s1")
    out["career_moves_per_year_of_age_s1"] = _safe_divide(moves, age)

    # 3. save_rate_pooled_by_shots_faced_obs
    save_cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    shot_cols = [f"Shots against per 90_s{k}" for k in range(1, 6)]
    num_sum = pd.Series(0.0, index=df.index)
    den_sum = pd.Series(0.0, index=df.index)
    any_joint = pd.Series(False, index=df.index)
    for sc, shc in zip(save_cols, shot_cols):
        sr = _get_numeric_column(df, sc)
        sh = _get_numeric_column(df, shc)
        joint = sr.notna() & sh.notna()
        num_sum = num_sum + (sr * sh).where(joint, 0.0)
        den_sum = den_sum + sh.where(joint, 0.0)
        any_joint = any_joint | joint
    pooled = _safe_divide(num_sum, den_sum) / 100.0
    out["save_rate_pooled_by_shots_faced_obs"] = pooled.where(any_joint, np.nan)

    # 4. career_minutes_total_observed
    minute_cols = [f"minutes_s{k}" for k in range(1, 6)]
    minutes = pd.DataFrame(
        {c: _get_numeric_column(df, c) for c in minute_cols}, index=df.index
    )
    out["career_minutes_total_observed"] = minutes.sum(axis=1, min_count=1)

    # 5. injury_mean_spell_days_s1
    inj_days = _get_numeric_column(df, "inj_days_out_s1")
    inj_count = _get_numeric_column(df, "inj_count_s1")
    out["injury_mean_spell_days_s1"] = _safe_divide(inj_days, inj_count)

    # 6. shots_against_workload_cv_obs
    shots = pd.DataFrame(
        {f"s{k}": _get_numeric_column(df, f"Shots against per 90_s{k}") for k in range(1, 6)},
        index=df.index,
    )
    n_obs = shots.notna().sum(axis=1)
    sd = shots.std(axis=1, ddof=1, skipna=True)
    mean = shots.mean(axis=1, skipna=True)
    cv_valid = (n_obs >= 2) & (mean > 0)
    cv = _safe_divide(sd, mean)
    out["shots_against_workload_cv_obs"] = cv.where(cv_valid, np.nan)

    # 7. long_pass_distance_volume_s1
    long_passes = _get_numeric_column(df, "Long passes per 90_s1")
    long_len = _get_numeric_column(df, "Average long pass length, m_s1")
    out["long_pass_distance_volume_s1"] = long_passes * long_len

    return out