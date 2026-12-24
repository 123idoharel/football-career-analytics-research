def _get_numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, base, n_slots=5):
    cols = [_get_numeric_column(df, f"{base}_s{k}").to_numpy() for k in range(1, n_slots + 1)]
    return np.column_stack(cols).astype(float)


def _masked_mean(mat):
    observed = ~np.isnan(mat)
    n = observed.sum(axis=1)
    total = np.where(observed, mat, 0.0).sum(axis=1)
    with np.errstate(all="ignore"):
        mean = np.where(n > 0, total / n, np.nan)
    return mean


def _ols_slope_over_observed(mat):
    # Vectorized equivalent of per-row np.polyfit(time, y, 1) over observed slots,
    # with time = -k so that s1 is the most recent season.
    n_slots = mat.shape[1]
    observed = ~np.isnan(mat)
    n = observed.sum(axis=1).astype(float)
    time = -np.arange(1, n_slots + 1, dtype=float)
    X = np.broadcast_to(time, mat.shape)
    Y0 = np.where(observed, mat, 0.0)
    with np.errstate(all="ignore"):
        mx = np.where(n > 0, np.where(observed, X, 0.0).sum(axis=1) / n, np.nan)
        my = np.where(n > 0, Y0.sum(axis=1) / n, np.nan)
        dx = np.where(observed, X - mx[:, None], 0.0)
        dy = np.where(observed, Y0 - my[:, None], 0.0)
        cov = (dx * dy).sum(axis=1)
        var = (dx * dx).sum(axis=1)
        slope = np.where((n >= 2) & (var > 0), cov / var, np.nan)
    return slope


def _safe_divide(numer, denom):
    numer = np.asarray(numer, dtype=float)
    denom = np.asarray(denom, dtype=float)
    valid = (~np.isnan(numer)) & (~np.isnan(denom)) & (denom != 0)
    with np.errstate(all="ignore"):
        return np.where(valid, numer / np.where(valid, denom, 1.0), np.nan)


def derive_features(df):
    index = df.index

    save_rate = _slot_matrix(df, "Save rate, %")
    prevented = _slot_matrix(df, "Prevented goals per 90")
    inj_days = _slot_matrix(df, "inj_days_out")
    minutes = _slot_matrix(df, "minutes")
    matches = _slot_matrix(df, "matches")

    # Save rate trend slope
    save_rate_trend_slope = _ols_slope_over_observed(save_rate)

    # Most recent save rate minus career-to-date mean over observed slots
    s1 = save_rate[:, 0]
    save_rate_mean = _masked_mean(save_rate)
    with np.errstate(all="ignore"):
        save_rate_momentum_vs_career = np.where(
            np.isnan(s1), np.nan, s1 - save_rate_mean
        )

    # Prevented goals career mean
    prevented_goals_career_mean = _masked_mean(prevented)

    # Sweeping intensity per shot faced
    exits_s1 = _get_numeric_column(df, "Exits per 90_s1").to_numpy()
    shots_s1 = _get_numeric_column(df, "Shots against per 90_s1").to_numpy()
    sweeping_intensity_per_shot_faced = _safe_divide(exits_s1, shots_s1)

    # Tier step change (positive = move to stronger league, lower tier number)
    tier_s1 = _get_numeric_column(df, "tier_s1").to_numpy()
    tier_s2 = _get_numeric_column(df, "tier_s2").to_numpy()
    with np.errstate(all="ignore"):
        tier_step_change = tier_s2 - tier_s1

    # Minutes per match, averaged over observed seasons
    minutes_per_match = _safe_divide(minutes, matches)
    minutes_per_match_career_mean = _masked_mean(minutes_per_match)

    # Injury days career mean
    injury_days_career_mean = _masked_mean(inj_days)

    # Market value to peak fee ratio
    mv_s1 = _get_numeric_column(df, "mv_start_eur_s1").to_numpy()
    peak_fee = _get_numeric_column(df, "tm_prior_max_fee_eur_s1").to_numpy()
    market_value_to_peak_fee_ratio = _safe_divide(mv_s1, peak_fee)

    result = pd.DataFrame(
        {
            "save_rate_trend_slope": save_rate_trend_slope,
            "save_rate_momentum_vs_career": save_rate_momentum_vs_career,
            "prevented_goals_career_mean": prevented_goals_career_mean,
            "sweeping_intensity_per_shot_faced": sweeping_intensity_per_shot_faced,
            "tier_step_change": tier_step_change,
            "minutes_per_match_career_mean": minutes_per_match_career_mean,
            "injury_days_career_mean": injury_days_career_mean,
            "market_value_to_peak_fee_ratio": market_value_to_peak_fee_ratio,
        },
        index=index,
    )
    return result