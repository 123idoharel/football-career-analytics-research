def _norm(s):
    return " ".join(str(s).strip().lower().split())


def _resolve_map(df):
    return {_norm(c): c for c in df.columns}


def _col(df, rmap, name, index):
    actual = rmap.get(_norm(name))
    if actual is None:
        return pd.Series(np.nan, index=index, dtype=float)
    return pd.to_numeric(df[actual], errors="coerce").astype(float)


def _slots(df, rmap, prefix, index, slots=range(1, 6)):
    return pd.DataFrame(
        {k: _col(df, rmap, f"{prefix}_s{k}", index) for k in slots},
        index=index,
    )


def _completed_passes_per90_history_mean(df, rmap, index):
    name = "completed_passes_per90_history_mean"
    P = _slots(df, rmap, "Passes per 90", index)
    A = _slots(df, rmap, "Accurate passes, %", index)
    vals = (P * A / 100.0).where(P.notna() & A.notna())
    return vals.mean(axis=1).rename(name)


def _interception_per_won_duel_style(df, rmap, index):
    name = "interception_per_won_duel_style"
    I = _slots(df, rmap, "Interceptions per 90", index)
    D = _slots(df, rmap, "Defensive duels per 90", index)
    W = _slots(df, rmap, "Defensive duels won, %", index)
    denom = D * W / 100.0
    valid = I.notna() & D.notna() & W.notna() & (denom > 0)
    ratio = (I / denom).where(valid)
    weights = D.where(valid)
    num = (ratio * weights).sum(axis=1, min_count=1)
    den = weights.sum(axis=1, min_count=1)
    return (num / den).where(den > 0).rename(name)


def _smart_passes_self_zscore_s1(df, rmap, index):
    name = "smart_passes_self_zscore_s1"
    S = _slots(df, rmap, "Smart passes per 90", index)
    n = S.notna().sum(axis=1)
    mu = S.mean(axis=1)
    sd = S.std(axis=1, ddof=1)
    s1 = S[1]
    z = (s1 - mu) / sd
    return z.where((n >= 2) & (sd > 0) & s1.notna()).rename(name)


def _progressive_runs_trend_slope(df, rmap, index):
    name = "progressive_runs_trend_slope"
    Y = _slots(df, rmap, "Progressive runs per 90", index)
    M = Y.notna().to_numpy(dtype=float)
    y = Y.fillna(0.0).to_numpy(dtype=float)
    t = -np.arange(1, 6, dtype=float)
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
    return pd.Series(slope, index=index, name=name, dtype=float)


def _box_touch_to_on_target_conversion(df, rmap, index):
    name = "box_touch_to_on_target_conversion"
    t1 = _col(df, rmap, "Touches in box per 90_s1", index)
    ot1 = _col(df, rmap, "Shots on target, %_s1", index)
    sh1 = _col(df, rmap, "Shots per 90_s1", index)
    denom = sh1 + 1.0
    res = t1 * (ot1 / 100.0) * (sh1 / denom)
    res = res.where(t1.notna() & ot1.notna() & sh1.notna() & (denom != 0))
    return res.rename(name)


def _final_third_accuracy_per_pass_length_mean(df, rmap, index):
    name = "final_third_accuracy_per_pass_length_mean"
    P = _slots(df, rmap, "Passes to final third per 90", index)
    A = _slots(df, rmap, "Accurate passes to final third, %", index)
    L = _slots(df, rmap, "Average pass length, m", index)
    valid = P.notna() & A.notna() & L.notna() & (L > 0)
    vals = ((P * A / 100.0) / L).where(valid)
    return vals.mean(axis=1).rename(name)


def _defensive_duel_win_rate_volume_weighted(df, rmap, index):
    name = "defensive_duel_win_rate_volume_weighted"
    D = _slots(df, rmap, "Defensive duels per 90", index)
    W = _slots(df, rmap, "Defensive duels won, %", index)
    valid = D.notna() & W.notna()
    num = (W * D).where(valid).sum(axis=1, min_count=1)
    den = D.where(valid).sum(axis=1, min_count=1)
    return (num / den).where(den > 0).rename(name)


def _xa_per90_recent_vs_prior_gap(df, rmap, index):
    name = "xa_per90_recent_vs_prior_gap"
    X = _slots(df, rmap, "xA per 90", index)
    cur = X[1]
    older_mean = X[[2, 3, 4, 5]].mean(axis=1)
    res = (cur - older_mean).where(cur.notna() & older_mean.notna())
    return res.rename(name)


def _xg_peak_to_recent_gap(df, rmap, index):
    name = "xg_peak_to_recent_gap"
    G = _slots(df, rmap, "xG per 90", index)
    mx = G.max(axis=1)
    return (mx - G[1]).where(G[1].notna()).rename(name)


def _def_actions_local_range_ratio(df, rmap, index):
    name = "def_actions_local_range_ratio"
    F = _slots(df, rmap, "Successful defensive actions per 90", index)
    cnt = F.notna().sum(axis=1)
    mx = F.max(axis=1)
    mn = F.min(axis=1)
    mean = F.mean(axis=1)
    rng = mx - mn
    return (rng / mean).where((cnt >= 2) & (mean != 0)).rename(name)


def build_derived_features(df):
    index = df.index
    rmap = _resolve_map(df)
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
        s = fn(df, rmap, index)
        cols[s.name] = s
    return pd.DataFrame(cols, index=index)