def _find_slot_columns(df, base, max_slots=5):
    lower_map = {str(c).lower(): c for c in df.columns}
    value_cols = {}
    avail_cols = {}
    for k in range(1, max_slots + 1):
        v_key = f"{base}_s{k}".lower()
        a_key = f"avail for {base}_s{k}".lower()
        if v_key in lower_map:
            value_cols[k] = lower_map[v_key]
        if a_key in lower_map:
            avail_cols[k] = lower_map[a_key]
    return value_cols, avail_cols


def _observed_matrix(df, base, max_slots=5):
    value_cols, avail_cols = _find_slot_columns(df, base, max_slots)
    if not value_cols:
        return None
    data = {}
    for k in sorted(value_cols):
        vals = pd.to_numeric(df[value_cols[k]], errors="coerce").astype(float)
        if k in avail_cols:
            avail = df[avail_cols[k]].fillna(False).astype(bool)
            vals = vals.where(avail)
        data[k] = vals
    return pd.DataFrame(data, index=df.index)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # save_rate_observed_cv
    m = _observed_matrix(df, "Save rate, %")
    if m is None:
        out["save_rate_observed_cv"] = _nan_series(df)
    else:
        cnt = m.notna().sum(axis=1)
        mean = m.mean(axis=1, skipna=True)
        std0 = m.std(axis=1, ddof=0, skipna=True)
        valid = (cnt >= 2) & mean.notna() & (mean != 0)
        cv = (std0 / mean.abs()).where(valid)
        out["save_rate_observed_cv"] = cv.astype(float)

    # prevented_goals_per90_observed_std
    m = _observed_matrix(df, "Prevented goals per 90")
    if m is None:
        out["prevented_goals_per90_observed_std"] = _nan_series(df)
    else:
        cnt = m.notna().sum(axis=1)
        std1 = m.std(axis=1, ddof=1, skipna=True)
        out["prevented_goals_per90_observed_std"] = std1.where(cnt >= 2).astype(float)

    # accurate_passes_pct_observed_mean
    m = _observed_matrix(df, "Accurate passes, %")
    if m is None:
        out["accurate_passes_pct_observed_mean"] = _nan_series(df)
    else:
        out["accurate_passes_pct_observed_mean"] = m.mean(axis=1, skipna=True).astype(float)

    # accurate_long_passes_pct_observed_mean
    m = _observed_matrix(df, "Accurate long passes, %")
    if m is None:
        out["accurate_long_passes_pct_observed_mean"] = _nan_series(df)
    else:
        out["accurate_long_passes_pct_observed_mean"] = m.mean(axis=1, skipna=True).astype(float)

    # clean_sheet_rate_observed_mean
    m = _observed_matrix(df, "Clean sheet rate")
    if m is None:
        out["clean_sheet_rate_observed_mean"] = _nan_series(df)
    else:
        out["clean_sheet_rate_observed_mean"] = m.mean(axis=1, skipna=True).astype(float)

    # successful_defensive_actions_per90_observed_mean
    m = _observed_matrix(df, "Successful defensive actions per 90")
    if m is None:
        out["successful_defensive_actions_per90_observed_mean"] = _nan_series(df)
    else:
        out["successful_defensive_actions_per90_observed_mean"] = m.mean(axis=1, skipna=True).astype(float)

    # aerial_duels_won_pct_observed_mean
    m = _observed_matrix(df, "Aerial duels won, %")
    if m is None:
        out["aerial_duels_won_pct_observed_mean"] = _nan_series(df)
    else:
        out["aerial_duels_won_pct_observed_mean"] = m.mean(axis=1, skipna=True).astype(float)

    # average_long_pass_length_observed_mean
    m = _observed_matrix(df, "Average long pass length, m")
    if m is None:
        out["average_long_pass_length_observed_mean"] = _nan_series(df)
    else:
        out["average_long_pass_length_observed_mean"] = m.mean(axis=1, skipna=True).astype(float)

    # vertical_passes_per90_observed_log_mean
    m = _observed_matrix(df, "Vertical passes per 90")
    if m is None:
        out["vertical_passes_per90_observed_log_mean"] = _nan_series(df)
    else:
        logged = m.where(m > -1)
        logged = np.log1p(logged)
        out["vertical_passes_per90_observed_log_mean"] = logged.mean(axis=1, skipna=True).astype(float)

    return out