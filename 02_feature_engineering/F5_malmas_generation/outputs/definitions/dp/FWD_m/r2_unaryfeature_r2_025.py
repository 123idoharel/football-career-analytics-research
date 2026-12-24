def _collect_slots(df, base):
    """Return {slot_index: numeric ndarray} for a base column.

    Accepts '<base>_s<k>' columns. If none exist, the bare '<base>' column is
    treated as slot 1. Returns an empty dict if the base column is absent.
    """
    found = {}
    prefix = base + "_s"
    for col in df.columns:
        if not isinstance(col, str):
            continue
        if col.startswith(prefix) and col[len(prefix):].isdigit():
            found[int(col[len(prefix):])] = col
    if not found and base in df.columns:
        found[1] = base
    return {
        k: pd.to_numeric(df[found[k]], errors="coerce").to_numpy(dtype=float)
        for k in sorted(found)
    }


def _pair_product_mean(df, base_a, base_b):
    n = len(df)
    A = _collect_slots(df, base_a)
    B = _collect_slots(df, base_b)
    total = np.zeros(n, dtype=float)
    cnt = np.zeros(n, dtype=float)
    for k in sorted(set(A) & set(B)):
        x, y = A[k], B[k]
        m = ~np.isnan(x) & ~np.isnan(y)
        total[m] += x[m] * y[m] / 100.0
        cnt[m] += 1.0
    out = np.full(n, np.nan, dtype=float)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def _volume_weighted_success(df):
    n = len(df)
    V = _collect_slots(df, "Offensive duels per 90")
    W = _collect_slots(df, "Offensive duels won, %")
    num = np.zeros(n, dtype=float)
    den = np.zeros(n, dtype=float)
    for k in sorted(set(V) & set(W)):
        v, w = V[k], W[k]
        m = ~np.isnan(v) & ~np.isnan(w)
        num[m] += v[m] * w[m] / 100.0
        den[m] += v[m]
    out = np.full(n, np.nan, dtype=float)
    ok = den > 0
    out[ok] = num[ok] / den[ok]
    return out


def _shot_quality_ratio(df):
    n = len(df)
    X_ = _collect_slots(df, "xG per 90")
    Y_ = _collect_slots(df, "Shots per 90")
    sx = np.zeros(n, dtype=float)
    sy = np.zeros(n, dtype=float)
    cnt = np.zeros(n, dtype=float)
    for k in sorted(set(X_) & set(Y_)):
        x, y = X_[k], Y_[k]
        m = ~np.isnan(x) & ~np.isnan(y)
        sx[m] += x[m]
        sy[m] += y[m]
        cnt[m] += 1.0
    out = np.full(n, np.nan, dtype=float)
    ok = cnt > 0
    mx = np.zeros(n, dtype=float)
    my = np.zeros(n, dtype=float)
    mx[ok] = sx[ok] / cnt[ok]
    my[ok] = sy[ok] / cnt[ok]
    valid = ok & (my > 0)
    out[valid] = mx[valid] / my[valid]
    return out


def _nonpenalty_goal_cv(df):
    n = len(df)
    S = _collect_slots(df, "Non-penalty goals per 90")
    out = np.full(n, np.nan, dtype=float)
    if not S:
        return out
    M = np.column_stack([S[k] for k in sorted(S)])
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1).astype(float)
    total = np.where(valid, M, 0.0).sum(axis=1)
    mean = np.zeros(n, dtype=float)
    ok = cnt > 0
    mean[ok] = total[ok] / cnt[ok]
    dev = np.where(valid, M - mean[:, None], 0.0)
    var = np.zeros(n, dtype=float)
    ok2 = cnt >= 2
    var[ok2] = (dev[ok2] ** 2).sum(axis=1) / (cnt[ok2] - 1.0)
    sd = np.sqrt(var)
    valid_out = ok2 & (mean > 0)
    out[valid_out] = sd[valid_out] / mean[valid_out]
    return out


def _trend_slope(df, base, min_slots=2):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    S = _collect_slots(df, base)
    if not S:
        return out
    ks = sorted(S)
    M = np.column_stack([S[k] for k in ks])
    t_all = -np.array(ks, dtype=float)
    for i in range(n):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= max(min_slots, 2):
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _head_goal_share(df):
    n = len(df)
    H = _collect_slots(df, "Head goals per 90")
    G = _collect_slots(df, "Goals per 90")
    hs = np.zeros(n, dtype=float)
    gs = np.zeros(n, dtype=float)
    for k in sorted(set(H) & set(G)):
        h, g = H[k], G[k]
        m = ~np.isnan(h) & ~np.isnan(g)
        hs[m] += h[m]
        gs[m] += g[m]
    out = np.full(n, np.nan, dtype=float)
    ok = gs > 0
    out[ok] = hs[ok] / gs[ok]
    return out


def _shots_peak_decline_gap(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    S = _collect_slots(df, "Shots per 90")
    if not S or 1 not in S:
        return out
    M = np.column_stack([S[k] for k in sorted(S)])
    has_peak = ~np.all(np.isnan(M), axis=1)
    peak = np.nanmax(np.where(has_peak[:, None], M, 0.0), axis=1)
    s1 = S[1]
    valid = has_peak & ~np.isnan(s1)
    out[valid] = peak[valid] - s1[valid]
    return out


def _xa_recent_vs_history(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    S = _collect_slots(df, "xA per 90")
    if 1 not in S:
        return out
    older = [S[k] for k in (2, 3, 4, 5) if k in S]
    if not older:
        return out
    M = np.column_stack(older)
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1).astype(float)
    total = np.where(valid, M, 0.0).sum(axis=1)
    s1 = S[1]
    ok = ~np.isnan(s1) & (cnt > 0)
    mean_old = np.zeros(n, dtype=float)
    mean_old[cnt > 0] = total[cnt > 0] / cnt[cnt > 0]
    out[ok] = s1[ok] - mean_old[ok]
    return out


def compute_forward_features(df):
    n = len(df)
    feats = {
        "offensive_duel_win_rate_volume_weighted": _volume_weighted_success(df),
        "successful_dribbles_per90_mean": _pair_product_mean(
            df, "Dribbles per 90", "Successful dribbles, %"
        ),
        "aerial_duels_won_per90_mean": _pair_product_mean(
            df, "Aerial duels per 90", "Aerial duels won, %"
        ),
        "shot_quality_career_ratio": _shot_quality_ratio(df),
        "progressive_passes_completed_per90_mean": _pair_product_mean(
            df, "Progressive passes per 90", "Accurate progressive passes, %"
        ),
        "non_penalty_goal_cv": _nonpenalty_goal_cv(df),
        "box_touch_trend_slope": _trend_slope(df, "Touches in box per 90", 2),
        "progressive_runs_trend_slope": _trend_slope(df, "Progressive runs per 90", 2),
        "head_goal_share_career": _head_goal_share(df),
        "shots_peak_decline_gap": _shots_peak_decline_gap(df),
        "xa_recent_vs_history_delta": _xa_recent_vs_history(df),
    }
    result = pd.DataFrame(
        {name: np.asarray(v, dtype=float).reshape(n) for name, v in feats.items()},
        index=df.index,
    )
    return result