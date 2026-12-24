def _get_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _slot_matrix(df, template, slots=(1, 2, 3, 4, 5)):
    return np.column_stack([_get_col(df, template.format(k)) for k in slots])


def _masked_mean(X):
    M = ~np.isnan(X)
    cnt = M.sum(axis=1)
    total = np.where(M, X, 0.0).sum(axis=1)
    out = np.full(X.shape[0], np.nan)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def _ols_slope(Y, t):
    n_rows = Y.shape[0]
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    tt = np.broadcast_to(np.asarray(t, dtype=float), Y.shape)
    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)
    tbar = np.where(M, tt, 0.0).sum(axis=1) / n_safe
    ybar = Y0.sum(axis=1) / n_safe
    dt = np.where(M, tt - tbar[:, None], 0.0)
    dy = np.where(M, Y0 - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    out = np.full(n_rows, np.nan)
    ok = (n >= 2) & (var > 0)
    out[ok] = cov[ok] / var[ok]
    return out


def _feature_completed_progressive_passes(df):
    n = len(df)
    pp = _slot_matrix(df, "Progressive passes per 90_s{}")
    acc = _slot_matrix(df, "Accurate progressive passes, %_s{}")
    completed = pp * acc / 100.0
    current = completed[:, 0]
    older = _masked_mean(completed[:, 1:])
    out = np.full(n, np.nan)
    ok = ~np.isnan(current) & ~np.isnan(older)
    out[ok] = current[ok] - older[ok]
    return out


def _feature_interception_trend_slope(df):
    Y = _slot_matrix(df, "Interceptions per 90_s{}")
    t = -np.arange(1, 6, dtype=float)
    return _ols_slope(Y, t)


def _feature_carry_to_pass_ratio_mean(df):
    runs = _slot_matrix(df, "Progressive runs per 90_s{}")
    passes = _slot_matrix(df, "Progressive passes per 90_s{}")
    valid = ~np.isnan(runs) & ~np.isnan(passes) & (passes > 0)
    passes_safe = np.where(valid, passes, 1.0)
    ratio = np.where(valid, runs / passes_safe, np.nan)
    return _masked_mean(ratio)


def _feature_directness_share_trend_slope(df):
    long_p = _slot_matrix(df, "Long passes per 90_s{}")
    passes = _slot_matrix(df, "Passes per 90_s{}")
    valid = ~np.isnan(long_p) & ~np.isnan(passes) & (passes > 0)
    passes_safe = np.where(valid, passes, 1.0)
    share = np.where(valid, long_p / passes_safe, np.nan)
    t = -np.arange(1, 6, dtype=float)
    return _ols_slope(share, t)


def _feature_defensive_success_rate(df):
    n = len(df)
    succ = _slot_matrix(df, "Successful defensive actions per 90_s{}")
    duels = _slot_matrix(df, "Defensive duels per 90_s{}")
    valid = ~np.isnan(succ) & ~np.isnan(duels) & (duels > 0)
    num = np.where(valid, succ, 0.0).sum(axis=1)
    den = np.where(valid, duels, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = valid.any(axis=1) & (den > 0)
    out[ok] = num[ok] / den[ok]
    return out


def _feature_injury_days_per_1000_minutes(df):
    n = len(df)
    inj = _slot_matrix(df, "inj_days_out_s{}")
    mins = _slot_matrix(df, "minutes_s{}")
    valid = ~np.isnan(inj) & ~np.isnan(mins) & (mins > 0)
    num = np.where(valid, 1000.0 * inj, 0.0).sum(axis=1)
    den = np.where(valid, mins, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = valid.any(axis=1) & (den > 0)
    out[ok] = num[ok] / den[ok]
    return out


def _feature_prior_moves_per_observed_season(df):
    n = len(df)
    tm = _get_col(df, "tm_prior_move_count_s1")
    passes = _slot_matrix(df, "Passes per 90_s{}")
    n_obs = (~np.isnan(passes)).sum(axis=1).astype(float)
    out = np.full(n, np.nan)
    ok = ~np.isnan(tm) & (n_obs > 0)
    out[ok] = tm[ok] / n_obs[ok]
    return out


def _feature_xg_peak_to_recent_gap(df):
    n = len(df)
    xg = _slot_matrix(df, "xG per 90_s{}")
    xg1 = xg[:, 0]
    mask = ~np.isnan(xg)
    peak = np.where(mask, xg, -np.inf).max(axis=1)
    ok = mask.any(axis=1) & ~np.isnan(xg1)
    out = np.full(n, np.nan)
    out[ok] = peak[ok] - xg1[ok]
    return out


def _feature_age_distance_from_peak(df):
    age = _get_col(df, "age_s1")
    return np.abs(age - 27.0)


def compute_derived_features(df):
    builders = {
        "completed_progressive_passes_recent_vs_history": _feature_completed_progressive_passes,
        "interception_trend_slope": _feature_interception_trend_slope,
        "carry_to_pass_progression_mix_mean": _feature_carry_to_pass_ratio_mean,
        "directness_share_trend_slope": _feature_directness_share_trend_slope,
        "defensive_action_success_rate_volume_weighted": _feature_defensive_success_rate,
        "injury_days_per_1000_minutes_history": _feature_injury_days_per_1000_minutes,
        "prior_moves_per_observed_season": _feature_prior_moves_per_observed_season,
        "xg_peak_to_recent_gap": _feature_xg_peak_to_recent_gap,
        "age_distance_from_midfield_peak": _feature_age_distance_from_peak,
    }
    result = {}
    for name, fn in builders.items():
        result[name] = pd.Series(fn(df), index=df.index, dtype=float)
    return pd.DataFrame(result, index=df.index)