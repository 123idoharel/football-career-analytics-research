def _num(s):
    return pd.to_numeric(s, errors="coerce").to_numpy(dtype=float)


def _slot_map(df, base):
    prefix = base + "_s"
    slots = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                slots[int(suffix)] = c
    return slots


def _has_base(df, bases):
    return all(len(_slot_map(df, b)) > 0 for b in bases)


def _keys(df, bases):
    s = set()
    for b in bases:
        s.update(_slot_map(df, b).keys())
    return sorted(s)


def _build(df, base, keys):
    slots = _slot_map(df, base)
    n = len(df)
    cols = [
        _num(df[slots[k]]) if k in slots else np.full(n, np.nan)
        for k in keys
    ]
    if not cols:
        return np.empty((n, 0), dtype=float)
    return np.column_stack(cols)


def _mean_obs(df, base):
    n = len(df)
    keys = _keys(df, [base])
    M = _build(df, base, keys)
    if M.shape[1] == 0:
        return np.full(n, np.nan)
    mask = ~np.isnan(M)
    cnt = mask.sum(axis=1)
    tot = np.where(mask, M, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    np.divide(tot, cnt, out=out, where=cnt >= 1)
    return out


def _weighted_rate(df, a, b):
    n = len(df)
    keys = _keys(df, [a, b])
    A = _build(df, a, keys)
    V = _build(df, b, keys)
    if A.shape[1] == 0:
        return np.full(n, np.nan)
    valid = ~np.isnan(A) & ~np.isnan(V)
    num = np.where(valid, A * V, 0.0).sum(axis=1)
    den = np.where(valid, V, 0.0).sum(axis=1)
    cnt = valid.sum(axis=1)
    ok = (cnt >= 1) & (den > 0)
    out = np.full(n, np.nan)
    np.divide(num, den, out=out, where=ok)
    return out


def _slope_obs(df, base):
    n = len(df)
    keys = _keys(df, [base])
    M = _build(df, base, keys)
    if M.shape[1] == 0:
        return np.full(n, np.nan)
    mask = ~np.isnan(M)
    K = np.array(keys, dtype=float)
    X = np.broadcast_to(-K, M.shape)
    cnt = mask.sum(axis=1)
    safe = np.maximum(cnt, 1)
    xbar = np.where(mask, X, 0.0).sum(axis=1) / safe
    ybar = np.where(mask, M, 0.0).sum(axis=1) / safe
    dx = np.where(mask, X - xbar[:, None], 0.0)
    dy = np.where(mask, M - ybar[:, None], 0.0)
    Sxx = (dx * dx).sum(axis=1)
    Sxy = (dx * dy).sum(axis=1)
    ok = (cnt >= 2) & (Sxx > 0)
    out = np.full(n, np.nan)
    np.divide(Sxy, Sxx, out=out, where=ok)
    return out


def _cv_obs(df, base):
    n = len(df)
    keys = _keys(df, [base])
    M = _build(df, base, keys)
    if M.shape[1] == 0:
        return np.full(n, np.nan)
    mask = ~np.isnan(M)
    cnt = mask.sum(axis=1)
    safe = np.maximum(cnt, 1)
    mean = np.where(mask, M, 0.0).sum(axis=1) / safe
    dev = np.where(mask, M - mean[:, None], 0.0)
    ss = (dev * dev).sum(axis=1)
    var = np.full(n, np.nan)
    np.divide(ss, np.maximum(cnt - 1, 1), out=var, where=cnt >= 2)
    std = np.sqrt(var)
    ok = (cnt >= 2) & (mean > 0)
    out = np.full(n, np.nan)
    np.divide(std, mean, out=out, where=ok)
    return out


def _feature_specs():
    return [
        ("xA_per_90_mean_obs", ["xA per 90"], lambda df: _mean_obs(df, "xA per 90")),
        ("forward_pass_accuracy_volume_weighted_obs",
         ["Accurate forward passes, %", "Forward passes per 90"],
         lambda df: _weighted_rate(df, "Accurate forward passes, %", "Forward passes per 90")),
        ("aerial_win_rate_volume_weighted_obs",
         ["Aerial duels won, %", "Aerial duels per 90"],
         lambda df: _weighted_rate(df, "Aerial duels won, %", "Aerial duels per 90")),
        ("shots_on_target_rate_mean_obs", ["Shots on target, %"],
         lambda df: _mean_obs(df, "Shots on target, %")),
        ("padj_interceptions_slope_obs", ["PAdj Interceptions"],
         lambda df: _slope_obs(df, "PAdj Interceptions")),
        ("successful_attacking_actions_mean_obs", ["Successful attacking actions per 90"],
         lambda df: _mean_obs(df, "Successful attacking actions per 90")),
        ("progressive_runs_mean_obs", ["Progressive runs per 90"],
         lambda df: _mean_obs(df, "Progressive runs per 90")),
        ("minutes_cv_obs", ["minutes"], lambda df: _cv_obs(df, "minutes")),
        ("offensive_duel_win_rate_volume_weighted_obs",
         ["Offensive duels won, %", "Offensive duels per 90"],
         lambda df: _weighted_rate(df, "Offensive duels won, %", "Offensive duels per 90")),
    ]


def build_derived_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)
    for name, bases, fn in _feature_specs():
        if _has_base(df, bases):
            values = fn(df)
        else:
            values = np.full(n, np.nan)
        out[name] = values
    return out