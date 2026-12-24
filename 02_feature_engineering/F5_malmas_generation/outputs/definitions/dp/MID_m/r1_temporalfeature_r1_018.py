def _col_or_nan(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _slots(df, base, ks):
    return np.column_stack([_col_or_nan(df, f"{base}_s{k}") for k in ks])


def _masked_mean(X):
    M = ~np.isnan(X)
    cnt = M.sum(axis=1)
    total = np.where(M, X, 0.0).sum(axis=1)
    out = np.full(X.shape[0], np.nan)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def _ols_slope_recency(Y):
    n_rows, n_cols = Y.shape
    t = -np.arange(1, n_cols + 1, dtype=float)
    M = ~np.isnan(Y)
    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)
    Y0 = np.where(M, Y, 0.0)
    tt = np.broadcast_to(t, Y.shape)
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


KS = [1, 2, 3, 4, 5]


def _feat_completed_progressive(df):
    pp = _slots(df, "Progressive passes per 90", KS)
    acc = _slots(df, "Accurate progressive passes, %", KS)
    completed = pp * acc / 100.0
    current = completed[:, 0]
    older = _masked_mean(completed[:, 1:])
    out = np.full(len(df), np.nan)
    ok = ~np.isnan(current) & ~np.isnan(older)
    out[ok] = current[ok] - older[ok]
    return out


def _feat_interception_trend(df):
    Y = _slots(df, "Interceptions per 90", KS)
    return _ols_slope_recency(Y)


def _feat_carry_to_pass_mean(df):
    runs = _slots(df, "Progressive runs per 90", KS)
    passes = _slots(df, "Progressive passes per 90", KS)
    valid = ~np.isnan(runs) & ~np.isnan(passes) & (passes > 0)
    passes_safe = np.where(valid, passes, 1.0)
    ratio = np.where(valid, runs / passes_safe, np.nan)
    return _masked_mean(ratio)


def _feat_directness_trend(df):
    long_p = _slots(df, "Long passes per 90", KS)
    passes = _slots(df, "Passes per 90", KS)
    valid = ~np.isnan(long_p) & ~np.isnan(passes) & (passes > 0)
    passes_safe = np.where(valid, passes, 1.0)
    share = np.where(valid, long_p / passes_safe, np.nan)
    return _ols_slope_recency(share)


def _feat_defensive_success_rate(df):
    n = len(df)
    succ = _slots(df, "Successful defensive actions per 90", KS)
    duels = _slots(df, "Defensive duels per 90", KS)
    valid = ~np.isnan(succ) & ~np.isnan(duels) & (duels > 0)
    num = np.where(valid, succ, 0.0).sum(axis=1)
    den = np.where(valid, duels, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = valid.any(axis=1) & (den > 0)
    out[ok] = num[ok] / den[ok]
    return out


def _feat_injury_per_1000_minutes(df):
    n = len(df)
    inj = _slots(df, "inj_days_out", KS)
    mins = _slots(df, "minutes", KS)
    valid = ~np.isnan(inj) & ~np.isnan(mins) & (mins > 0)
    num = np.where(valid, 1000.0 * inj, 0.0).sum(axis=1)
    den = np.where(valid, mins, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = valid.any(axis=1) & (den > 0)
    out[ok] = num[ok] / den[ok]
    return out


def _feat_prior_moves_per_season(df):
    n = len(df)
    tm = _col_or_nan(df, "tm_prior_move_count_s1")
    passes = _slots(df, "Passes per 90", KS)
    n_obs = (~np.isnan(passes)).sum(axis=1).astype(float)
    out = np.full(n, np.nan)
    ok = ~np.isnan(tm) & (n_obs > 0)
    out[ok] = tm[ok] / n_obs[ok]
    return out


def _feat_xg_peak_gap(df):
    n = len(df)
    xg = _slots(df, "xG per 90", KS)
    xg1 = xg[:, 0]
    mask = ~np.isnan(xg)
    peak = np.where(mask, xg, -np.inf).max(axis=1)
    ok = mask.any(axis=1) & ~np.isnan(xg1)
    out = np.full(n, np.nan)
    out[ok] = peak[ok] - xg1[ok]
    return out


def _feat_age_distance_from_peak(df):
    age = _col_or_nan(df, "age_s1")
    return np.abs(age - 27.0)


def compute_derived_features(df):
    builders = {
        "completed_progressive_passes_recent_vs_history": _feat_completed_progressive,
        "interception_trend_slope": _feat_interception_trend,
        "carry_to_pass_progression_mix_mean": _feat_carry_to_pass_mean,
        "directness_share_trend_slope": _feat_directness_trend,
        "defensive_action_success_rate_volume_weighted": _feat_defensive_success_rate,
        "injury_days_per_1000_minutes_history": _feat_injury_per_1000_minutes,
        "prior_moves_per_observed_season": _feat_prior_moves_per_season,
        "xg_peak_to_recent_gap": _feat_xg_peak_gap,
        "age_distance_from_midfield_peak": _feat_age_distance_from_peak,
    }
    result = {}
    for name, fn in builders.items():
        result[name] = pd.Series(np.asarray(fn(df), dtype=float), index=df.index, dtype=float)
    return pd.DataFrame(result, index=df.index)