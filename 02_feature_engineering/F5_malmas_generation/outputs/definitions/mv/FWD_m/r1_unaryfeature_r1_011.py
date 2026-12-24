_N_SLOTS = 5


def _safe_divide(numer, denom):
    numer = np.asarray(numer, dtype=float)
    denom = np.asarray(denom, dtype=float)
    out = np.full(numer.shape, np.nan, dtype=float)
    valid = np.isfinite(denom) & (denom != 0)
    np.divide(numer, denom, out=out, where=valid)
    return out


def _slot_matrix(df, base):
    n = len(df)
    vals = np.full((n, _N_SLOTS), np.nan, dtype=float)
    obs = np.zeros((n, _N_SLOTS), dtype=bool)
    for k in range(1, _N_SLOTS + 1):
        col = f"{base}_s{k}"
        if col not in df.columns:
            continue
        v = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        ok = ~np.isnan(v)
        avail_col = f"avail_s{k}"
        if avail_col in df.columns:
            avail = df[avail_col].fillna(False).astype(bool).to_numpy()
            ok = ok & avail
        vals[:, k - 1] = np.where(ok, v, np.nan)
        obs[:, k - 1] = ok
    return vals, obs


def _observed_cv(vals, obs):
    cnt = obs.sum(axis=1).astype(float)
    total = np.where(obs, vals, 0.0).sum(axis=1)
    mean = _safe_divide(total, cnt)
    dev = np.where(obs, vals - mean[:, None], 0.0)
    var = _safe_divide((dev ** 2).sum(axis=1), cnt - 1)
    sd = np.sqrt(var)
    cv = _safe_divide(sd, mean)
    cv = np.where((cnt >= 2) & (mean != 0), cv, np.nan)
    return cv


def _observed_slope(vals, obs):
    t = -np.arange(1, _N_SLOTS + 1, dtype=float)
    m = obs.astype(float)
    cnt = m.sum(axis=1)
    y = np.where(obs, vals, 0.0)
    mt = _safe_divide(m @ t, cnt)
    my = _safe_divide(y.sum(axis=1), cnt)
    dt = np.where(obs, t[None, :] - mt[:, None], 0.0)
    dy = np.where(obs, vals - my[:, None], 0.0)
    num = (dt * dy).sum(axis=1)
    den = (dt * dt).sum(axis=1)
    slope = _safe_divide(num, den)
    slope = np.where(cnt >= 2, slope, np.nan)
    return slope


def _observed_mean(vals, obs):
    cnt = obs.sum(axis=1).astype(float)
    total = np.where(obs, vals, 0.0).sum(axis=1)
    mean = _safe_divide(total, cnt)
    return np.where(cnt >= 1, mean, np.nan)


def _recent_vs_history(vals, obs):
    recent_obs = obs[:, 0]
    recent = np.where(recent_obs, vals[:, 0], np.nan)
    prior_obs = obs[:, 1:]
    prior_vals = vals[:, 1:]
    prior_cnt = prior_obs.sum(axis=1).astype(float)
    prior_total = np.where(prior_obs, prior_vals, 0.0).sum(axis=1)
    prior_mean = _safe_divide(prior_total, prior_cnt)
    result = recent - prior_mean
    valid = recent_obs & (prior_cnt >= 1) & np.isfinite(prior_mean)
    return np.where(valid, result, np.nan)


def _head_goal_share_s1(df):
    head_col = "Head goals per 90_s1"
    goal_col = "Goals per 90_s1"
    n = len(df)
    if head_col not in df.columns or goal_col not in df.columns:
        return np.full(n, np.nan, dtype=float)
    head = pd.to_numeric(df[head_col], errors="coerce").to_numpy(dtype=float)
    goals = pd.to_numeric(df[goal_col], errors="coerce").to_numpy(dtype=float)
    share = _safe_divide(head, goals)
    valid = (~np.isnan(head)) & (~np.isnan(goals)) & (goals != 0)
    return np.where(valid, share, np.nan)


def derive_features(df):
    index = df.index
    out = {}

    vals, obs = _slot_matrix(df, "Aerial duels won, %")
    out["aerial_duel_win_cv_observed"] = _observed_cv(vals, obs)

    vals, obs = _slot_matrix(df, "Goals per 90")
    out["goals_per90_cv_observed"] = _observed_cv(vals, obs)

    vals, obs = _slot_matrix(df, "Touches in box per 90")
    out["touches_in_box_trend_slope"] = _observed_slope(vals, obs)

    out["head_goal_share_s1"] = _head_goal_share_s1(df)

    vals, obs = _slot_matrix(df, "minutes")
    out["minutes_trend_slope"] = _observed_slope(vals, obs)

    vals, obs = _slot_matrix(df, "Successful attacking actions per 90")
    out["attacking_actions_trend_slope"] = _observed_slope(vals, obs)

    vals, obs = _slot_matrix(df, "Progressive runs per 90")
    out["progressive_runs_recent_vs_history"] = _recent_vs_history(vals, obs)

    vals, obs = _slot_matrix(df, "Offensive duels per 90")
    out["offensive_duel_volume_mean_observed"] = _observed_mean(vals, obs)

    result = pd.DataFrame(out, index=index)
    return result