def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    return pd.DataFrame({c: _numeric_column(df, c) for c in cols}, index=df.index)


def _row_slope(values_matrix, x_positions):
    Y = values_matrix.to_numpy(dtype=float)
    X = np.asarray(x_positions, dtype=float)
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    Xb = np.broadcast_to(X, Y.shape)
    Mf = M.astype(float)

    n = Mf.sum(axis=1)
    n_safe = np.maximum(n, 1.0)
    xbar = (Mf * Xb).sum(axis=1) / n_safe
    ybar = (Mf * Y0).sum(axis=1) / n_safe

    dx = Xb - xbar[:, None]
    dy = Y0 - ybar[:, None]
    cov = (Mf * dx * dy).sum(axis=1)
    den = (Mf * dx * dx).sum(axis=1)

    valid = (n >= 2) & (den > 0)
    den_safe = np.where(valid, den, 1.0)
    slope = np.where(valid, cov / den_safe, np.nan)
    return pd.Series(slope, index=values_matrix.index, dtype=float)


def derive_keeper_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Save rate observed mean and trend slope
    save = _slot_matrix(df, "Save rate, %")
    out["save_rate_observed_mean"] = save.mean(axis=1, skipna=True)
    out["save_rate_trend_slope"] = _row_slope(save, [1, 2, 3, 4, 5])

    # 2. Conceded to xG against ratio (season 1)
    conceded = _numeric_column(df, "Conceded goals per 90_s1")
    xga = _numeric_column(df, "xG against per 90_s1")
    xga_guarded = xga.where(xga > 0)
    out["conceded_to_xg_against_ratio_s1"] = conceded / xga_guarded

    # 3. Prevented goals observed mean
    prevented = _slot_matrix(df, "Prevented goals per 90")
    out["prevented_goals_observed_mean"] = prevented.mean(axis=1, skipna=True)

    # 4. League tier change s1 vs s2
    tier_s1 = _numeric_column(df, "tier_s1")
    tier_s2 = _numeric_column(df, "tier_s2")
    out["league_tier_change_s1_vs_s2"] = tier_s2 - tier_s1

    # 5. Market value log momentum s1 vs s2
    mv_s1 = _numeric_column(df, "mv_season_end_eur_s1")
    mv_s2 = _numeric_column(df, "mv_season_end_eur_s2")
    mv_s1_pos = mv_s1.where(mv_s1 > 0)
    mv_s2_pos = mv_s2.where(mv_s2 > 0)
    out["market_value_log_momentum_s1_s2"] = (
        np.log(mv_s1_pos) - np.log(mv_s2_pos)
    )

    # 6. Long pass share s1
    long_passes = _numeric_column(df, "Long passes per 90_s1")
    passes = _numeric_column(df, "Passes per 90_s1")
    passes_guarded = passes.where(passes > 0)
    out["long_pass_share_s1"] = long_passes / passes_guarded

    # 7. Injury days per observed season
    inj_days = _slot_matrix(df, "inj_days_out")
    inj_sum = inj_days.sum(axis=1, skipna=True)
    inj_count = inj_days.notna().sum(axis=1).astype(float)
    inj_count_guarded = inj_count.where(inj_count > 0)
    out["injury_days_per_observed_season"] = inj_sum / inj_count_guarded

    # 8. Minutes per appearance trend s1 vs s2
    minutes_s1 = _numeric_column(df, "minutes_s1")
    matches_s1 = _numeric_column(df, "matches_s1")
    minutes_s2 = _numeric_column(df, "minutes_s2")
    matches_s2 = _numeric_column(df, "matches_s2")
    mpa_s1 = minutes_s1 / matches_s1.where(matches_s1 > 0)
    mpa_s2 = minutes_s2 / matches_s2.where(matches_s2 > 0)
    out["minutes_per_appearance_trend_s1_s2"] = mpa_s1 - mpa_s2

    # 9. Career moves per year s1
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    age = _numeric_column(df, "age_s1")
    out["career_moves_per_year_s1"] = moves / age.where(age > 0)

    # 10. Club tier observed mean
    club_tier = _slot_matrix(df, "club_tier")
    out["club_tier_observed_mean"] = club_tier.mean(axis=1, skipna=True)

    return out