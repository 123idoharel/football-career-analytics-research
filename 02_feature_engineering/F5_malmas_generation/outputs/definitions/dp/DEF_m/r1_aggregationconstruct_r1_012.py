_SLOT_IDX = [1, 2, 3, 4, 5]
_SLOT_T = -np.array([1.0, 2.0, 3.0, 4.0, 5.0])


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, name):
    return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)


def _slot_matrix(df, template):
    n = len(df)
    cols = []
    for k in _SLOT_IDX:
        name = template.format(k)
        if name in df.columns:
            cols.append(_num(df, name))
        else:
            cols.append(np.full(n, np.nan))
    return np.column_stack(cols)


def _safe_div(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    out = np.full(np.broadcast(a, b).shape, np.nan)
    mask = np.isfinite(a) & np.isfinite(b) & (b != 0)
    out[mask] = a[mask] / b[mask] if a.shape == b.shape else (np.broadcast_to(a, out.shape)[mask] / np.broadcast_to(b, out.shape)[mask])
    return out


def _slope_relative(Y):
    obs = np.isfinite(Y)
    n_obs = obs.sum(axis=1)
    safe_n = np.where(n_obs > 0, n_obs, 1)
    Yz = np.where(obs, Y, 0.0)
    T = np.broadcast_to(_SLOT_T, Y.shape)
    Tz = np.where(obs, T, 0.0)
    tbar = Tz.sum(axis=1) / safe_n
    ybar = Yz.sum(axis=1) / safe_n
    dt = np.where(obs, T - tbar[:, None], 0.0)
    dy = np.where(obs, Yz - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    slope = _safe_div(cov, var)
    enough = n_obs >= 2
    slope = np.where(enough, slope, np.nan)
    rel = _safe_div(slope, np.where(enough, ybar, np.nan))
    return rel


def _nan_series(df, name):
    return pd.Series(np.full(len(df), np.nan), index=df.index, name=name)


def derive_features(df):
    out = {}
    n = len(df)

    # 1. injury_free_season_share_observed
    name = "injury_free_season_share_observed"
    cols = [f"inj_count_s{k}" for k in _SLOT_IDX]
    if _has_cols(df, cols):
        M = _slot_matrix(df, "inj_count_s{}")
        obs = np.isfinite(M)
        n_obs = obs.sum(axis=1)
        zeros = (obs & (M == 0)).sum(axis=1)
        vals = _safe_div(zeros, n_obs)
        out[name] = pd.Series(vals, index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 2. interception_to_tackle_ratio_s1
    name = "interception_to_tackle_ratio_s1"
    cols = ["PAdj Interceptions_s1", "PAdj Sliding tackles_s1"]
    if _has_cols(df, cols):
        vals = _safe_div(_num(df, cols[0]), _num(df, cols[1]))
        out[name] = pd.Series(vals, index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 3. pass_completion_trend_slope_observed
    name = "pass_completion_trend_slope_observed"
    cols = [f"Accurate passes, %_s{k}" for k in _SLOT_IDX]
    if _has_cols(df, cols):
        Y = _slot_matrix(df, "Accurate passes, %_s{}")
        out[name] = pd.Series(_slope_relative(Y), index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 4. foul_per_defensive_duel_mean_observed
    name = "foul_per_defensive_duel_mean_observed"
    cols = []
    for k in _SLOT_IDX:
        cols += [f"Fouls per 90_s{k}", f"Defensive duels per 90_s{k}"]
    if _has_cols(df, cols):
        F = _slot_matrix(df, "Fouls per 90_s{}")
        D = _slot_matrix(df, "Defensive duels per 90_s{}")
        R = np.full(F.shape, np.nan)
        for j in range(F.shape[1]):
            R[:, j] = _safe_div(F[:, j], D[:, j])
        ok = np.isfinite(R)
        count = ok.sum(axis=1)
        total = np.where(ok, R, 0.0).sum(axis=1)
        vals = _safe_div(total, count)
        out[name] = pd.Series(vals, index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 5. defensive_workload_trend_slope_observed
    name = "defensive_workload_trend_slope_observed"
    cols = [f"Defensive duels per 90_s{k}" for k in _SLOT_IDX]
    if _has_cols(df, cols):
        Y = _slot_matrix(df, "Defensive duels per 90_s{}")
        out[name] = pd.Series(_slope_relative(Y), index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 6. completed_progressive_volume_s1
    name = "completed_progressive_volume_s1"
    cols = ["Accurate progressive passes, %_s1", "Progressive passes per 90_s1"]
    if _has_cols(df, cols):
        a = _num(df, cols[0])
        b = _num(df, cols[1])
        vals = b * a / 100.0
        out[name] = pd.Series(vals, index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 7. long_pass_share_s1
    name = "long_pass_share_s1"
    cols = ["Long passes per 90_s1", "Passes per 90_s1"]
    if _has_cols(df, cols):
        vals = _safe_div(_num(df, cols[0]), _num(df, cols[1]))
        out[name] = pd.Series(vals, index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    # 8. step_adjusted_ground_duel_success_s1
    name = "step_adjusted_ground_duel_success_s1"
    cols = ["Defensive duels won, %_s1", "tier_d", "tier_s1"]
    if _has_cols(df, cols):
        pct = _num(df, cols[0])
        tier_d = _num(df, cols[1])
        tier_s1 = _num(df, cols[2])
        vals = (tier_s1 - tier_d) * pct / 100.0
        out[name] = pd.Series(vals, index=df.index, name=name)
    else:
        out[name] = _nan_series(df, name)

    return pd.DataFrame(out, index=df.index)