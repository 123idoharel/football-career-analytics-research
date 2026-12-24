def _safe_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_matrix(df, names):
    cols = [_safe_col(df, n) for n in names]
    return pd.concat(cols, axis=1, keys=range(len(cols)))


def _nonzero(s):
    return s.where(s != 0)


def _positive(s):
    return s.where(s > 0)


def _log_positive(s):
    return np.log(_positive(s))


def _obs_slope_matrix(X_values, t_values):
    X = np.asarray(X_values, dtype=float)
    M = ~np.isnan(X)
    Mf = M.astype(float)
    t = np.asarray(t_values, dtype=float)
    n = Mf.sum(axis=1)
    n_safe = np.where(n > 0, n, np.nan)

    X0 = np.where(M, X, 0.0)
    tb = (Mf * t[None, :]).sum(axis=1) / n_safe
    xb = (Mf * X0).sum(axis=1) / n_safe

    tc = t[None, :] - tb[:, None]
    xc = X0 - xb[:, None]

    cov = (Mf * tc * xc).sum(axis=1) / n_safe
    var = (Mf * tc ** 2).sum(axis=1) / n_safe
    var_s = np.where(var > 0, var, np.nan)

    slope = cov / var_s
    slope = np.where(n >= 2, slope, np.nan)
    return pd.Series(slope)


def _derive_features(df):
    out = {}

    # 1. goal_overperformance_xG_mean_obs
    diffs = []
    for k in range(1, 6):
        g = _safe_col(df, f"Goals per 90_s{k}")
        x = _safe_col(df, f"xG per 90_s{k}")
        diffs.append(g - x)
    diff_df = pd.concat(diffs, axis=1)
    out["goal_overperformance_xG_mean_obs"] = diff_df.mean(axis=1, skipna=True)

    # 2. goals_per90_cv_obs
    goals = _safe_matrix(df, [f"Goals per 90_s{k}" for k in range(1, 6)])
    counts = goals.notna().sum(axis=1)
    g_mean = goals.mean(axis=1, skipna=True)
    g_std = goals.std(axis=1, skipna=True, ddof=0)
    g_mean_safe = _nonzero(g_mean)
    cv = g_std / g_mean_safe
    out["goals_per90_cv_obs"] = cv.where(counts >= 2)

    # 3. league_tier_step_up_s2_to_s1
    tier_s1 = _safe_col(df, "tier_s1")
    tier_s2 = _safe_col(df, "tier_s2")
    out["league_tier_step_up_s2_to_s1"] = tier_s2 - tier_s1

    # 4. club_tier_change_s2_to_s1
    club_s1 = _safe_col(df, "club_tier_s1")
    club_s2 = _safe_col(df, "club_tier_s2")
    out["club_tier_change_s2_to_s1"] = club_s2 - club_s1

    # 5. average_shot_quality_s1
    xg_s1 = _safe_col(df, "xG per 90_s1")
    shots_s1 = _safe_col(df, "Shots per 90_s1")
    out["average_shot_quality_s1"] = xg_s1 / _nonzero(shots_s1)

    # 6. xA_trend_slope_obs
    xa = _safe_matrix(df, [f"xA per 90_s{k}" for k in range(1, 6)])
    slope = _obs_slope_matrix(xa.to_numpy(dtype=float), [-1, -2, -3, -4, -5])
    out["xA_trend_slope_obs"] = pd.Series(slope.to_numpy(), index=df.index)

    # 7. minutes_per_appearance_s1
    minutes_s1 = _safe_col(df, "minutes_s1")
    matches_s1 = _safe_col(df, "matches_s1")
    out["minutes_per_appearance_s1"] = minutes_s1 / _nonzero(matches_s1)

    # 8. injury_unavailability_share_obs
    inj = _safe_matrix(df, [f"inj_days_out_s{k}" for k in range(1, 6)])
    out["injury_unavailability_share_obs"] = inj.mean(axis=1, skipna=True) / 365.0

    # 9. in_season_valuation_log_change_s1
    mv_start = _safe_col(df, "mv_season_start_eur_s1")
    mv_end = _safe_col(df, "mv_season_end_eur_s1")
    out["in_season_valuation_log_change_s1"] = _log_positive(mv_end) - _log_positive(mv_start)

    # 10. valuation_to_career_peak_fee_ratio_log
    tm_peak = _safe_col(df, "tm_prior_max_fee_eur_s1")
    out["valuation_to_career_peak_fee_ratio_log"] = _log_positive(mv_end) - _log_positive(tm_peak)

    # 11. successful_dribbles_per90_s1
    succ_pct = _safe_col(df, "Successful dribbles, %_s1")
    dribbles = _safe_col(df, "Dribbles per 90_s1")
    out["successful_dribbles_per90_s1"] = (succ_pct / 100.0) * dribbles

    return out


def derive_features(df):
    feats = _derive_features(df)
    result = pd.DataFrame(
        {name: pd.Series(values, index=df.index) if not isinstance(values, pd.Series)
         else values.reindex(df.index)
         for name, values in feats.items()},
        index=df.index,
    )
    return result