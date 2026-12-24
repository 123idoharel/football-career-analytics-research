def _has_base(df, base):
    prefix = base + "_s"
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix) and c[len(prefix):].isdigit():
            return True
    return False


def _slot_indices(df, bases):
    ks = set()
    for base in bases:
        prefix = base + "_s"
        for c in df.columns:
            if isinstance(c, str) and c.startswith(prefix) and c[len(prefix):].isdigit():
                ks.add(int(c[len(prefix):]))
    return sorted(ks)


def _matrix(df, base, ks):
    n = len(df)
    out = np.full((n, len(ks)), np.nan, dtype=float)
    for j, k in enumerate(ks):
        col = f"{base}_s{k}"
        if col in df.columns:
            out[:, j] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _safe_mean(vals):
    # vals: (n, m) array with NaN for invalid slots; returns per-row mean or NaN
    valid = ~np.isnan(vals)
    cnt = valid.sum(axis=1)
    total = np.where(valid, vals, 0.0).sum(axis=1)
    return np.where(cnt > 0, total / np.maximum(cnt, 1), np.nan)


def _feature_weighted_def_duel_win_mean(df):
    bases = ["Defensive duels won, %", "minutes"]
    ks = _slot_indices(df, bases)
    if not ks or not all(_has_base(df, b) for b in bases):
        return np.full(len(df), np.nan)
    Y = _matrix(df, bases[0], ks)
    W = _matrix(df, bases[1], ks)
    M = (~np.isnan(Y)) & (~np.isnan(W))
    num = np.where(M, W * Y, 0.0).sum(axis=1)
    den = np.where(M, W, 0.0).sum(axis=1)
    cnt = M.sum(axis=1)
    ok = (cnt >= 1) & (den != 0)
    return np.where(ok, num / np.where(den != 0, den, 1.0), np.nan)


def _feature_interception_share(df):
    bases = ["Interceptions per 90", "Sliding tackles per 90"]
    ks = _slot_indices(df, bases)
    if not ks or not all(_has_base(df, b) for b in bases):
        return np.full(len(df), np.nan)
    I = _matrix(df, bases[0], ks)
    S = _matrix(df, bases[1], ks)
    denom = I + S
    M = (~np.isnan(I)) & (~np.isnan(S)) & (denom > 0)
    ratio = np.where(M, I / np.where(M, denom, 1.0), np.nan)
    return _safe_mean(ratio)


def _feature_aerial_trend_slope(df):
    base = "Aerial duels won, %"
    ks = _slot_indices(df, [base])
    if not ks or not _has_base(df, base):
        return np.full(len(df), np.nan)
    Y = _matrix(df, base, ks)
    x = -np.array(ks, dtype=float)
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    n = Mf.sum(axis=1)
    safe_n = np.where(n > 0, n, 1.0)
    mx = (Mf * x).sum(axis=1) / safe_n
    my = np.where(M, Y, 0.0).sum(axis=1) / safe_n
    dx = x[None, :] - mx[:, None]
    dy = np.where(M, Y - my[:, None], 0.0)
    cov = (Mf * dx * dy).sum(axis=1)
    var = (Mf * dx * dx).sum(axis=1)
    ok = (n >= 2) & (var > 0)
    return np.where(ok, cov / np.where(var > 0, var, 1.0), np.nan)


def _feature_club_tier_change(df):
    base = "club_tier"
    ks = _slot_indices(df, [base])
    if not ks or not _has_base(df, base):
        return np.full(len(df), np.nan)
    Y = _matrix(df, base, ks)  # ks ascending: smallest k = most recent
    obs = ~np.isnan(Y)
    m = len(ks)
    cnt = obs.sum(axis=1)
    idx_recent = np.argmax(obs, axis=1)              # smallest observed k
    idx_oldest = m - 1 - np.argmax(obs[:, ::-1], axis=1)  # largest observed k
    rows = np.arange(len(df))
    recent_val = Y[rows, idx_recent]
    oldest_val = Y[rows, idx_oldest]
    return np.where(cnt >= 2, recent_val - oldest_val, np.nan)


def _feature_mean_club_tier(df):
    base = "club_tier"
    ks = _slot_indices(df, [base])
    if not ks or not _has_base(df, base):
        return np.full(len(df), np.nan)
    Y = _matrix(df, base, ks)
    return _safe_mean(Y)


def _feature_fouls_per_successful_def(df):
    bases = ["Fouls per 90", "Successful defensive actions per 90"]
    ks = _slot_indices(df, bases)
    if not ks or not all(_has_base(df, b) for b in bases):
        return np.full(len(df), np.nan)
    F = _matrix(df, bases[0], ks)
    S = _matrix(df, bases[1], ks)
    M = (~np.isnan(F)) & (~np.isnan(S)) & (S > 0)
    ratio = np.where(M, F / np.where(M, S, 1.0), np.nan)
    return _safe_mean(ratio)


def _feature_final_third_completions(df):
    bases = ["Passes to final third per 90", "Accurate passes to final third, %"]
    ks = _slot_indices(df, bases)
    if not ks or not all(_has_base(df, b) for b in bases):
        return np.full(len(df), np.nan)
    P = _matrix(df, bases[0], ks)
    A = _matrix(df, bases[1], ks)
    M = (~np.isnan(P)) & (~np.isnan(A))
    vals = np.where(M, P * A / 100.0, np.nan)
    return _safe_mean(vals)


def _feature_successful_passes_per90(df):
    bases = ["Passes per 90", "Accurate passes, %"]
    ks = _slot_indices(df, bases)
    if not ks or not all(_has_base(df, b) for b in bases):
        return np.full(len(df), np.nan)
    P = _matrix(df, bases[0], ks)
    A = _matrix(df, bases[1], ks)
    M = (~np.isnan(P)) & (~np.isnan(A))
    vals = np.where(M, P * A / 100.0, np.nan)
    return _safe_mean(vals)


def derive_features(df):
    feature_funcs = {
        "minutes_weighted_def_duel_win_mean": _feature_weighted_def_duel_win_mean,
        "interception_share_of_ground_defending_mean": _feature_interception_share,
        "aerial_duel_win_trend_slope": _feature_aerial_trend_slope,
        "club_tier_change_since_oldest": _feature_club_tier_change,
        "mean_club_tier_observed": _feature_mean_club_tier,
        "fouls_per_successful_def_action_mean": _feature_fouls_per_successful_def,
        "final_third_completions_per90_mean": _feature_final_third_completions,
        "successful_passes_per90_mean": _feature_successful_passes_per90,
    }
    out = {}
    for name, func in feature_funcs.items():
        out[name] = np.asarray(func(df), dtype=float)
    return pd.DataFrame(out, index=df.index)