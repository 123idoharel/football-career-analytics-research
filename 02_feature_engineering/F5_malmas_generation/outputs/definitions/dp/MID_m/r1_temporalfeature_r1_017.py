def _safe_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _stack(df, names):
    return np.column_stack([_safe_col(df, nm) for nm in names])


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


_T_RECENCY = -np.arange(1, 6, dtype=float)

_PP = ["Progressive passes per 90_s1", "Progressive passes per 90_s2", "Progressive passes per 90_s3",
       "Progressive passes per 90_s4", "Progressive passes per 90_s5"]
_ACC = ["Accurate progressive passes, %_s1", "Accurate progressive passes, %_s2", "Accurate progressive passes, %_s3",
        "Accurate progressive passes, %_s4", "Accurate progressive passes, %_s5"]
_INTERCEPT = ["Interceptions per 90_s1", "Interceptions per 90_s2", "Interceptions per 90_s3",
              "Interceptions per 90_s4", "Interceptions per 90_s5"]
_PR_RUNS = ["Progressive runs per 90_s1", "Progressive runs per 90_s2", "Progressive runs per 90_s3",
            "Progressive runs per 90_s4", "Progressive runs per 90_s5"]
_PASSES = ["Passes per 90_s1", "Passes per 90_s2", "Passes per 90_s3", "Passes per 90_s4", "Passes per 90_s5"]
_LONG = ["Long passes per 90_s1", "Long passes per 90_s2", "Long passes per 90_s3",
         "Long passes per 90_s4", "Long passes per 90_s5"]
_DEF_SUCC = ["Successful defensive actions per 90_s1", "Successful defensive actions per 90_s2",
             "Successful defensive actions per 90_s3", "Successful defensive actions per 90_s4",
             "Successful defensive actions per 90_s5"]
_DEF_DUEL = ["Defensive duels per 90_s1", "Defensive duels per 90_s2", "Defensive duels per 90_s3",
             "Defensive duels per 90_s4", "Defensive duels per 90_s5"]
_INJ = ["inj_days_out_s1", "inj_days_out_s2", "inj_days_out_s3", "inj_days_out_s4", "inj_days_out_s5"]
_MIN = ["minutes_s1", "minutes_s2", "minutes_s3", "minutes_s4", "minutes_s5"]
_XG = ["xG per 90_s1", "xG per 90_s2", "xG per 90_s3", "xG per 90_s4", "xG per 90_s5"]


def _feat_completed_progressive(df):
    pp = _stack(df, _PP)
    acc = _stack(df, _ACC)
    completed = pp * acc / 100.0
    current = completed[:, 0]
    older = _masked_mean(completed[:, 1:])
    out = np.full(len(df), np.nan)
    ok = ~np.isnan(current) & ~np.isnan(older)
    out[ok] = current[ok] - older[ok]
    return out


def _feat_interception_trend(df):
    Y = _stack(df, _INTERCEPT)
    return _ols_slope(Y, _T_RECENCY)


def _feat_carry_to_pass_mean(df):
    runs = _stack(df, _PR_RUNS)
    passes = _stack(df, _PP)
    valid = ~np.isnan(runs) & ~np.isnan(passes) & (passes > 0)
    passes_safe = np.where(valid, passes, 1.0)
    ratio = np.where(valid, runs / passes_safe, np.nan)
    return _masked_mean(ratio)


def _feat_directness_trend(df):
    long_p = _stack(df, _LONG)
    passes = _stack(df, _PASSES)
    valid = ~np.isnan(long_p) & ~np.isnan(passes) & (passes > 0)
    passes_safe = np.where(valid, passes, 1.0)
    share = np.where(valid, long_p / passes_safe, np.nan)
    return _ols_slope(share, _T_RECENCY)


def _feat_defensive_success_rate(df):
    n = len(df)
    succ = _stack(df, _DEF_SUCC)
    duels = _stack(df, _DEF_DUEL)
    valid = ~np.isnan(succ) & ~np.isnan(duels) & (duels > 0)
    num = np.where(valid, succ, 0.0).sum(axis=1)
    den = np.where(valid, duels, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = valid.any(axis=1) & (den > 0)
    out[ok] = num[ok] / den[ok]
    return out


def _feat_injury_per_1000_minutes(df):
    n = len(df)
    inj = _stack(df, _INJ)
    mins = _stack(df, _MIN)
    valid = ~np.isnan(inj) & ~np.isnan(mins) & (mins > 0)
    num = np.where(valid, 1000.0 * inj, 0.0).sum(axis=1)
    den = np.where(valid, mins, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = valid.any(axis=1) & (den > 0)
    out[ok] = num[ok] / den[ok]
    return out


def _feat_prior_moves_per_season(df):
    n = len(df)
    tm = _safe_col(df, "tm_prior_move_count_s1")
    passes = _stack(df, _PASSES)
    n_obs = (~np.isnan(passes)).sum(axis=1).astype(float)
    out = np.full(n, np.nan)
    ok = ~np.isnan(tm) & (n_obs > 0)
    out[ok] = tm[ok] / n_obs[ok]
    return out


def _feat_xg_peak_gap(df):
    n = len(df)
    xg = _stack(df, _XG)
    xg1 = xg[:, 0]
    mask = ~np.isnan(xg)
    peak = np.where(mask, xg, -np.inf).max(axis=1)
    ok = mask.any(axis=1) & ~np.isnan(xg1)
    out = np.full(n, np.nan)
    out[ok] = peak[ok] - xg1[ok]
    return out


def _feat_age_distance_from_peak(df):
    age = _safe_col(df, "age_s1")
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
        result[name] = pd.Series(fn(df), index=df.index, dtype=float)
    return pd.DataFrame(result, index=df.index)