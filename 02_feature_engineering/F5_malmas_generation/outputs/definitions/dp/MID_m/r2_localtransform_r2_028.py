def _slots(df, prefix):
    cols = [f"{prefix}_s{k}" for k in range(1, 6)]
    if any(c not in df.columns for c in cols):
        return None
    out = df[cols].apply(pd.to_numeric, errors="coerce").astype(float)
    out.columns = range(5)
    return out


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _completed_passes_per90_history_mean(df):
    name = "completed_passes_per90_history_mean"
    P = _slots(df, "Passes per 90")
    A = _slots(df, "Accurate passes, %")
    if P is None or A is None:
        return _nan_series(df, name)
    valid = P.notna() & A.notna()
    vals = (P * A / 100.0).where(valid)
    return vals.mean(axis=1).rename(name)


def _interception_per_won_duel_style(df):
    name = "interception_per_won_duel_style"
    I = _slots(df, "Interceptions per 90")
    D = _slots(df, "Defensive duels per 90")
    W = _slots(df, "Defensive duels won, %")
    if I is None or D is None or W is None:
        return _nan_series(df, name)
    denom = D * W / 100.0
    valid = I.notna() & D.notna() & W.notna() & (denom > 0)
    ratio = (I / denom).where(valid)
    weights = D.where(valid)
    num = (ratio * weights).sum(axis=1, min_count=1)
    den = weights.sum(axis=1, min_count=1)
    res = (num / den).where(den > 0)
    return res.rename(name)


def _smart_passes_self_zscore_s1(df):
    name = "smart_passes_self_zscore_s1"
    S = _slots(df, "Smart passes per 90")
    if S is None:
        return _nan_series(df, name)
    n = S.notna().sum(axis=1)
    mu = S.mean(axis=1)
    sd = S.std(axis=1, ddof=1)
    s1 = S[0]
    z = (s1 - mu) / sd
    res = z.where((n >= 2) & (sd > 0) & s1.notna())
    return res.rename(name)


def _progressive_runs_trend_slope(df):
    name = "progressive_runs_trend_slope"
    Y = _slots(df, "Progressive runs per 90")
    if Y is None:
        return _nan_series(df, name)
    M = Y.notna().to_numpy(dtype=float)
    y = Y.fillna(0.0).to_numpy(dtype=float)
    t = -np.arange(1, 6, dtype=float)  # t = -k for k = 1..5
    n = M.sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    tbar = (M * t).sum(axis=1) / n_safe
    ybar = (M * y).sum(axis=1) / n_safe
    dt = t[None, :] - tbar[:, None]
    dy = y - ybar[:, None]
    Sxy = (M * dt * dy).sum(axis=1)
    Sxx = (M * dt ** 2).sum(axis=1)
    valid = (n >= 2) & (Sxx > 0)
    Sxx_safe = np.where(valid, Sxx, 1.0)
    slope = np.where(valid, Sxy / Sxx_safe, np.nan)
    return pd.Series(slope, index=df.index, name=name, dtype=float)


def _box_touch_to_on_target_conversion(df):
    name = "box_touch_to_on_target_conversion"
    T = _slots(df, "Touches in box per 90")
    OT = _slots(df, "Shots on target, %")
    SH = _slots(df, "Shots per 90")
    if T is None or OT is None or SH is None:
        return _nan_series(df, name)
    t1 = T[0]
    ot1 = OT[0]
    sh1 = SH[0]
    denom = sh1 + 1.0
    res = t1 * (ot1 / 100.0) * (sh1 / denom)
    res = res.where(t1.notna() & ot1.notna() & sh1.notna() & (denom != 0))
    return res.rename(name)


def _final_third_accuracy_per_pass_length_mean(df):
    name = "final_third_accuracy_per_pass_length_mean"
    P = _slots(df, "Passes to final third per 90")
    A = _slots(df, "Accurate passes to final third, %")
    L = _slots(df, "Average pass length, m")
    if P is None or A is None or L is None:
        return _nan_series(df, name)
    valid = P.notna() & A.notna() & L.notna() & (L > 0)
    vals = ((P * A / 100.0) / L).where(valid)
    return vals.mean(axis=1).rename(name)


def _defensive_duel_win_rate_volume_weighted(df):
    name = "defensive_duel_win_rate_volume_weighted"
    D = _slots(df, "Defensive duels per 90")
    W = _slots(df, "Defensive duels won, %")
    if D is None or W is None:
        return _nan_series(df, name)
    valid = D.notna() & W.notna()
    num = (W * D).where(valid).sum(axis=1, min_count=1)
    den = D.where(valid).sum(axis=1, min_count=1)
    res = (num / den).where(den > 0)
    return res.rename(name)


def _xa_per90_recent_vs_prior_gap(df):
    name = "xa_per90_recent_vs_prior_gap"
    X = _slots(df, "xA per 90")
    if X is None:
        return _nan_series(df, name)
    cur = X[0]
    older_mean = X[[1, 2, 3, 4]].mean(axis=1)
    res = cur - older_mean
    res = res.where(cur.notna() & older_mean.notna())
    return res.rename(name)


def _xg_peak_to_recent_gap(df):
    name = "xg_peak_to_recent_gap"
    G = _slots(df, "xG per 90")
    if G is None:
        return _nan_series(df, name)
    mx = G.max(axis=1)
    res = (mx - G[0]).where(G[0].notna())
    return res.rename(name)


def _def_actions_local_range_ratio(df):
    name = "def_actions_local_range_ratio"
    F = _slots(df, "Successful defensive actions per 90")
    if F is None:
        return _nan_series(df, name)
    cnt = F.notna().sum(axis=1)
    mx = F.max(axis=1)
    mn = F.min(axis=1)
    mean = F.mean(axis=1)
    rng = mx - mn
    res = (rng / mean).where((cnt >= 2) & (mean != 0))
    return res.rename(name)


def build_derived_features(df):
    builders = [
        _completed_passes_per90_history_mean,
        _interception_per_won_duel_style,
        _smart_passes_self_zscore_s1,
        _progressive_runs_trend_slope,
        _box_touch_to_on_target_conversion,
        _final_third_accuracy_per_pass_length_mean,
        _defensive_duel_win_rate_volume_weighted,
        _xa_per90_recent_vs_prior_gap,
        _xg_peak_to_recent_gap,
        _def_actions_local_range_ratio,
    ]
    cols = {}
    for fn in builders:
        s = fn(df)
        cols[s.name] = s
    return pd.DataFrame(cols, index=df.index)