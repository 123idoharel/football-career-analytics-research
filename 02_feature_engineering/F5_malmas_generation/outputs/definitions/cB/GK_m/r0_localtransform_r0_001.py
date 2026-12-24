def _slot_columns(df, base_name, slots=range(1, 6)):
    return [f"{base_name}_s{k}" for k in slots]


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base columns: {missing}")


def _numeric_frame(df, cols):
    return df[cols].apply(pd.to_numeric, errors="coerce")


def build_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. prevented_goals_mean_observed
    cols = ["Prevented goals per 90_s1", "Prevented goals per 90_s2", "Prevented goals per 90_s3",
            "Prevented goals per 90_s4", "Prevented goals per 90_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols)
    out["prevented_goals_mean_observed"] = m.mean(axis=1, skipna=True)
    out.loc[m.notna().sum(axis=1) < 1, "prevented_goals_mean_observed"] = np.nan

    # 2. save_rate_trend_slope_observed
    cols = ["Save rate, %_s1", "Save rate, %_s2", "Save rate, %_s3", "Save rate, %_s4", "Save rate, %_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols).to_numpy(dtype=float)
    x_all = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    slopes = np.full(m.shape[0], np.nan)
    for i in range(m.shape[0]):
        row = m[i]
        obs = ~np.isnan(row)
        if obs.sum() >= 2:
            x = x_all[obs]
            y = row[obs]
            xm, ym = x.mean(), y.mean()
            var_x = ((x - xm) ** 2).sum()
            if var_x > 0:
                slopes[i] = ((x - xm) * (y - ym)).sum() / var_x
    out["save_rate_trend_slope_observed"] = slopes

    # 3. log_market_value_growth_observed
    cols = ["mv_start_eur_s1", "mv_start_eur_s2", "mv_start_eur_s3", "mv_start_eur_s4", "mv_start_eur_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols).to_numpy(dtype=float)
    growth = np.full(m.shape[0], np.nan)
    for i in range(m.shape[0]):
        row = m[i]
        obs_idx = np.where(~np.isnan(row))[0]
        if len(obs_idx) >= 2:
            v_recent = row[0]
            v_oldest = row[obs_idx[-1]]
            if not np.isnan(v_recent) and v_recent > 0 and v_oldest > 0:
                growth[i] = np.log(v_recent) - np.log(v_oldest)
    out["log_market_value_growth_observed"] = growth

    # 4. current_value_to_career_peak_fee_ratio
    cols = ["tm_prior_max_fee_eur_s1", "mv_start_eur_s1"]
    _check_columns(df, cols)
    fee = pd.to_numeric(df["tm_prior_max_fee_eur_s1"], errors="coerce")
    mv = pd.to_numeric(df["mv_start_eur_s1"], errors="coerce")
    valid = (fee > 0) & mv.notna()
    ratio = pd.Series(np.nan, index=df.index, dtype=float)
    ratio[valid] = mv[valid] / fee[valid]
    out["current_value_to_career_peak_fee_ratio"] = ratio

    # 5. league_tier_movement_observed
    cols = ["tier_s1", "tier_s2", "tier_s3", "tier_s4", "tier_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols).to_numpy(dtype=float)
    movement = np.full(m.shape[0], np.nan)
    for i in range(m.shape[0]):
        row = m[i]
        obs_idx = np.where(~np.isnan(row))[0]
        if len(obs_idx) >= 2 and not np.isnan(row[0]):
            movement[i] = row[obs_idx[-1]] - row[0]
    out["league_tier_movement_observed"] = movement

    # 6. regular_starter_season_share
    cols = ["minutes_s1", "minutes_s2", "minutes_s3", "minutes_s4", "minutes_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols)
    observed = m.notna().sum(axis=1)
    starter = (m >= 1500).sum(axis=1)
    share = starter / observed.replace(0, np.nan)
    out["regular_starter_season_share"] = share.astype(float)

    # 7. injury_days_out_mean_observed
    cols = ["inj_days_out_s1", "inj_days_out_s2", "inj_days_out_s3", "inj_days_out_s4", "inj_days_out_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols)
    out["injury_days_out_mean_observed"] = m.mean(axis=1, skipna=True)
    out.loc[m.notna().sum(axis=1) < 1, "injury_days_out_mean_observed"] = np.nan

    # 8. shot_workload_mean_observed
    cols = ["Shots against per 90_s1", "Shots against per 90_s2", "Shots against per 90_s3",
            "Shots against per 90_s4", "Shots against per 90_s5"]
    _check_columns(df, cols)
    m = _numeric_frame(df, cols)
    out["shot_workload_mean_observed"] = m.mean(axis=1, skipna=True)
    out.loc[m.notna().sum(axis=1) < 1, "shot_workload_mean_observed"] = np.nan

    # 9. conceded_to_xg_against_ratio_observed
    cols = []
    for k in range(1, 6):
        cols += [f"Conceded goals per 90_s{k}", f"xG against per 90_s{k}"]
    _check_columns(df, cols)
    ratios = []
    for k in range(1, 6):
        c = pd.to_numeric(df[f"Conceded goals per 90_s{k}"], errors="coerce")
        x = pd.to_numeric(df[f"xG against per 90_s{k}"], errors="coerce")
        valid = c.notna() & x.notna() & (x > 0)
        r = pd.Series(np.nan, index=df.index, dtype=float)
        r[valid] = c[valid] / x[valid]
        ratios.append(r)
    ratio_df = pd.concat(ratios, axis=1)
    out["conceded_to_xg_against_ratio_observed"] = ratio_df.mean(axis=1, skipna=True)

    return out[[
        "prevented_goals_mean_observed",
        "save_rate_trend_slope_observed",
        "log_market_value_growth_observed",
        "current_value_to_career_peak_fee_ratio",
        "league_tier_movement_observed",
        "regular_starter_season_share",
        "injury_days_out_mean_observed",
        "shot_workload_mean_observed",
        "conceded_to_xg_against_ratio_observed",
    ]]