def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _slot_matrix(df, pattern):
    cols = [_get_numeric(df, pattern.format(k)) for k in range(1, 6)]
    return np.column_stack(cols)


def _recency_weighted_mean(Y):
    w = np.array([0.6 ** (k - 1) for k in range(1, 6)], dtype=float)
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    num = (Y0 * w).sum(axis=1)
    den = (M * w).sum(axis=1)
    return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


def _ls_slope(Y):
    t = np.array([4.0, 3.0, 2.0, 1.0, 0.0])
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    n = M.sum(axis=1)
    n_safe = np.where(n > 0, n, 1)
    tbar = (M * t).sum(axis=1) / n_safe
    ybar = Y0.sum(axis=1) / n_safe
    dt = np.where(M, t[None, :] - tbar[:, None], 0.0)
    dy = np.where(M, Y0 - ybar[:, None], 0.0)
    Sxy = (dt * dy).sum(axis=1)
    Sxx = (dt * dt).sum(axis=1)
    valid = (n >= 2) & (Sxx > 0)
    return np.where(valid, Sxy / np.where(Sxx > 0, Sxx, 1.0), np.nan)


def _injury_share(Y):
    M = ~np.isnan(Y)
    n_obs = M.sum(axis=1)
    n_pos = ((Y > 0) & M).sum(axis=1)
    return np.where(n_obs > 0, n_pos / np.where(n_obs > 0, n_obs, 1), np.nan)


def _ratio_safe_div(num, den):
    ok = (~np.isnan(num)) & (~np.isnan(den)) & (den > 0)
    return np.where(ok, num / np.where(den > 0, den, 1.0), np.nan)


def _compute_long_pass_delta(Y):
    s1 = Y[:, 0]
    older = Y[:, 1:]
    M_old = ~np.isnan(older)
    n_old = M_old.sum(axis=1)
    old_sum = np.where(M_old, older, 0.0).sum(axis=1)
    old_mean = np.where(n_old > 0, old_sum / np.where(n_old > 0, n_old, 1), np.nan)
    valid = (~np.isnan(s1)) & (n_old >= 1)
    return np.where(valid, s1 - old_mean, np.nan)


def _log_ratio(pre, start):
    valid = (~np.isnan(pre)) & (~np.isnan(start)) & (pre > 0) & (start > 0)
    pre_safe = np.where(valid, pre, 1.0)
    start_safe = np.where(valid, start, 1.0)
    return np.where(valid, np.log(pre_safe) - np.log(start_safe), np.nan)


def derive_goalkeeper_transfer_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    # Prevented goals recency-weighted mean
    pg = _slot_matrix(df, "Prevented goals per 90_s{}")
    out["prevented_goals_recency_weighted_mean"] = _recency_weighted_mean(pg)

    # Save rate trend slope
    sr = _slot_matrix(df, "Save rate, %_s{}")
    out["save_rate_trend_slope"] = _ls_slope(sr)

    # Tier move delta
    tier_d = _get_numeric(df, "tier_d")
    tier_s1 = _get_numeric(df, "tier_s1")
    out["tier_move_delta"] = np.where(
        (~np.isnan(tier_d)) & (~np.isnan(tier_s1)), tier_d - tier_s1, np.nan
    )

    # Minutes per match in s1
    minutes_s1 = _get_numeric(df, "minutes_s1")
    matches_s1 = _get_numeric(df, "matches_s1")
    out["minutes_per_match_s1"] = _ratio_safe_div(minutes_s1, matches_s1)

    # Injury season share
    inj = _slot_matrix(df, "inj_count_s{}")
    out["injury_season_share"] = _injury_share(inj)

    # Club tier move delta
    club_d = _get_numeric(df, "club_tier_d")
    club_s1 = _get_numeric(df, "club_tier_s1")
    out["club_tier_move_delta"] = np.where(
        (~np.isnan(club_d)) & (~np.isnan(club_s1)), club_d - club_s1, np.nan
    )

    # xG against recency-weighted mean
    xga = _slot_matrix(df, "xG against per 90_s{}")
    out["xg_against_recency_weighted_mean"] = _recency_weighted_mean(xga)

    # Long pass length recent vs history
    lpl = _slot_matrix(df, "Average long pass length, m_s{}")
    out["long_pass_length_recent_vs_history"] = _compute_long_pass_delta(lpl)

    # Clean sheet rate trend slope
    cs = _slot_matrix(df, "clean_sheet_rate_s{}")
    out["clean_sheet_rate_trend_slope"] = _ls_slope(cs)

    # Log market value ratio pre-transfer to s1
    mv_pre = _get_numeric(df, "mv_pre_transfer_eur")
    mv_s1 = _get_numeric(df, "mv_season_start_eur_s1")
    out["log_market_value_ratio_pre_transfer_to_s1"] = _log_ratio(mv_pre, mv_s1)

    return out