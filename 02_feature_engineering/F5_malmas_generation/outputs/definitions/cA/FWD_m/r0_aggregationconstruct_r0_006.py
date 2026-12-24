def _get_series(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base):
    return pd.DataFrame(
        {k: _get_series(df, f"{base}_s{k}") for k in range(1, 6)},
        index=df.index,
    )


def _row_slope(values, times):
    arr = values.to_numpy(dtype=float)
    t = np.asarray(times, dtype=float)
    out = np.full(arr.shape[0], np.nan)
    for i in range(arr.shape[0]):
        row = arr[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            out[i] = np.polyfit(t[mask], row[mask], 1)[0]
    return pd.Series(out, index=values.index)


def derive_features(df):
    out = {}

    # 1. Non-penalty goal overperformance (mean over observed slots)
    goals_np = _slot_frame(df, "Non-penalty goals per 90")
    xg = _slot_frame(df, "xG per 90")
    out["np_goal_overperformance_mean_obs"] = (goals_np - xg).mean(axis=1, skipna=True)

    # 2. Goal conversion trend slope (t = -k, s1 most recent)
    conv = _slot_frame(df, "Goal conversion, %")
    times = [-k for k in range(1, 6)]
    out["goal_conversion_trend_slope"] = _row_slope(conv, times)

    # 3. Successful offensive duels per 90 (mean over observed slots)
    duels_rate = _slot_frame(df, "Offensive duels per 90")
    duels_pct = _slot_frame(df, "Offensive duels won, %")
    out["successful_offensive_duels_per90_mean_obs"] = (
        duels_rate * duels_pct / 100.0
    ).mean(axis=1, skipna=True)

    # 4. Successful progressive passes per 90 (mean over observed slots)
    prog_rate = _slot_frame(df, "Progressive passes per 90")
    prog_pct = _slot_frame(df, "Accurate progressive passes, %")
    out["successful_progressive_passes_per90_mean_obs"] = (
        prog_rate * prog_pct / 100.0
    ).mean(axis=1, skipna=True)

    # 5. Injury days per 1000 minutes (over slots where both are observed)
    inj = _slot_frame(df, "inj_days_out")
    mins = _slot_frame(df, "minutes")
    both = inj.notna() & mins.notna()
    sum_inj = inj.where(both).sum(axis=1, min_count=1)
    sum_min = mins.where(both).sum(axis=1, min_count=1)
    inj_ratio = 1000.0 * sum_inj / sum_min
    out["injury_days_per_1000_minutes_obs"] = inj_ratio.where(sum_min != 0)

    # 6. Club tier change, s1 vs s2 (null if either is null)
    tier_s1 = _get_series(df, "club_tier_s1")
    tier_s2 = _get_series(df, "club_tier_s2")
    out["club_tier_change_s1_vs_s2"] = tier_s1 - tier_s2

    # 7. Assist overperformance (mean over observed slots)
    assists = _slot_frame(df, "Assists per 90")
    xa = _slot_frame(df, "xA per 90")
    out["assist_overperformance_mean_obs"] = (assists - xa).mean(axis=1, skipna=True)

    # 8. Log market value trend slope (only positive, non-null values)
    mv = _slot_frame(df, "mv_start_eur")
    log_mv = np.log(mv.where(mv > 0))
    out["log_market_value_trend_slope"] = _row_slope(log_mv, times)

    # 9. Club moves per career year (s1)
    moves = _get_series(df, "tm_prior_move_count_s1")
    age = _get_series(df, "age_s1")
    out["club_moves_per_career_year"] = (moves / age).where(age > 0)

    # 10. Goals per 90 coefficient of variation (ddof=0)
    goals90 = _slot_frame(df, "Goals per 90")
    n_obs = goals90.notna().sum(axis=1)
    g_mean = goals90.mean(axis=1, skipna=True)
    g_std = goals90.std(axis=1, ddof=0, skipna=True)
    out["goals_per90_coefficient_of_variation_obs"] = (g_std / g_mean).where(
        (n_obs >= 2) & (g_mean != 0)
    )

    return pd.DataFrame(out, index=df.index)