def _nan_array(n):
    return np.full(n, np.nan, dtype=float)


def _slot_columns(df, base):
    prefix = base + "_s"
    found = {}
    for col in df.columns:
        if isinstance(col, str) and col.startswith(prefix):
            suffix = col[len(prefix):]
            if suffix.isdigit():
                found[int(suffix)] = col
    return dict(sorted(found.items()))


def _slot_arrays(df, base):
    arrays = {}
    for k, col in _slot_columns(df, base).items():
        arrays[k] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return arrays


def _slot_matrix(df, base):
    arrays = _slot_arrays(df, base)
    ks = sorted(arrays)
    if not ks:
        return ks, np.empty((len(df), 0), dtype=float)
    return ks, np.column_stack([arrays[k] for k in ks])


def _product_mean(df, col_a, col_b):
    n = len(df)
    A = _slot_arrays(df, col_a)
    B = _slot_arrays(df, col_b)
    total = np.zeros(n, dtype=float)
    cnt = np.zeros(n, dtype=float)
    for k in set(A) & set(B):
        x, y = A[k], B[k]
        m = ~np.isnan(x) & ~np.isnan(y)
        total[m] += x[m] * y[m] / 100.0
        cnt[m] += 1.0
    safe = np.where(cnt > 0, cnt, 1.0)
    return np.where(cnt > 0, total / safe, np.nan)


def _volume_weighted_success(df):
    n = len(df)
    vol = _slot_arrays(df, "Offensive duels per 90")
    win = _slot_arrays(df, "Offensive duels won, %")
    num = np.zeros(n, dtype=float)
    den = np.zeros(n, dtype=float)
    for k in set(vol) & set(win):
        v, w = vol[k], win[k]
        m = ~np.isnan(v) & ~np.isnan(w)
        num[m] += v[m] * w[m] / 100.0
        den[m] += v[m]
    return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


def _shot_quality_ratio(df):
    n = len(df)
    xg = _slot_arrays(df, "xG per 90")
    sh = _slot_arrays(df, "Shots per 90")
    sx = np.zeros(n, dtype=float)
    sy = np.zeros(n, dtype=float)
    cnt = np.zeros(n, dtype=float)
    for k in set(xg) & set(sh):
        x, y = xg[k], sh[k]
        m = ~np.isnan(x) & ~np.isnan(y)
        sx[m] += x[m]
        sy[m] += y[m]
        cnt[m] += 1.0
    safe = np.where(cnt > 0, cnt, 1.0)
    X = sx / safe
    Y = sy / safe
    valid = (cnt > 0) & (Y > 0)
    return np.where(valid, X / np.where(Y > 0, Y, 1.0), np.nan)


def _nonpenalty_goal_cv(df):
    n = len(df)
    _, M = _slot_matrix(df, "Non-penalty goals per 90")
    if M.shape[1] == 0:
        return _nan_array(n)
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1).astype(float)
    total = np.where(valid, M, 0.0).sum(axis=1)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    mean = total / safe_cnt
    dev = np.where(valid, M - mean[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / np.where(cnt > 1, cnt - 1.0, 1.0)
    sd = np.sqrt(var)
    valid_out = (cnt >= 2) & (mean > 0)
    return np.where(valid_out, sd / np.where(mean > 0, mean, 1.0), np.nan)


def _trend_slope(df, base, min_slots):
    n = len(df)
    ks, M = _slot_matrix(df, base)
    out = _nan_array(n)
    if M.shape[1] == 0:
        return out
    t_all = -np.array(ks, dtype=float)
    for i in range(n):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= max(min_slots, 2):
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _head_goal_share(df):
    n = len(df)
    hd = _slot_arrays(df, "Head goals per 90")
    gl = _slot_arrays(df, "Goals per 90")
    hs = np.zeros(n, dtype=float)
    gs = np.zeros(n, dtype=float)
    for k in set(hd) & set(gl):
        h, g = hd[k], gl[k]
        m = ~np.isnan(h) & ~np.isnan(g)
        hs[m] += h[m]
        gs[m] += g[m]
    return np.where(gs > 0, hs / np.where(gs > 0, gs, 1.0), np.nan)


def _shots_peak_decline_gap(df):
    n = len(df)
    arrays = _slot_arrays(df, "Shots per 90")
    if not arrays:
        return _nan_array(n)
    ks = sorted(arrays)
    M = np.column_stack([arrays[k] for k in ks])
    filled = np.where(np.isnan(M), -np.inf, M)
    peak = filled.max(axis=1)
    has_peak = np.isfinite(peak)
    peak_safe = np.where(has_peak, peak, 0.0)
    s1 = arrays.get(1, _nan_array(n))
    valid = has_peak & ~np.isnan(s1)
    s1_safe = np.where(np.isnan(s1), 0.0, s1)
    return np.where(valid, peak_safe - s1_safe, np.nan)


def _xa_recent_vs_history(df):
    n = len(df)
    arrays = _slot_arrays(df, "xA per 90")
    s1 = arrays.get(1, _nan_array(n))
    older = [arrays[k] for k in (2, 3, 4, 5) if k in arrays]
    if not older:
        return _nan_array(n)
    M = np.column_stack(older)
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1).astype(float)
    total = np.where(valid, M, 0.0).sum(axis=1)
    mean_old = np.where(cnt > 0, total / np.where(cnt > 0, cnt, 1.0), np.nan)
    ok = ~np.isnan(s1) & (cnt > 0)
    s1_safe = np.where(np.isnan(s1), 0.0, s1)
    mean_safe = np.where(cnt > 0, mean_old, 0.0)
    return np.where(ok, s1_safe - mean_safe, np.nan)


def compute_forward_features(df):
    n = len(df)
    out = {
        "offensive_duel_win_rate_volume_weighted": _volume_weighted_success(df),
        "successful_dribbles_per90_mean": _product_mean(
            df, "Dribbles per 90", "Successful dribbles, %"
        ),
        "aerial_duels_won_per90_mean": _product_mean(
            df, "Aerial duels per 90", "Aerial duels won, %"
        ),
        "shot_quality_career_ratio": _shot_quality_ratio(df),
        "progressive_passes_completed_per90_mean": _product_mean(
            df, "Progressive passes per 90", "Accurate progressive passes, %"
        ),
        "non_penalty_goal_cv": _nonpenalty_goal_cv(df),
        "box_touch_trend_slope": _trend_slope(
            df, "Touches in box per 90", min_slots=2
        ),
        "progressive_runs_trend_slope": _trend_slope(
            df, "Progressive runs per 90", min_slots=2
        ),
        "head_goal_share_career": _head_goal_share(df),
        "shots_peak_decline_gap": _shots_peak_decline_gap(df),
        "xa_recent_vs_history_delta": _xa_recent_vs_history(df),
    }
    return pd.DataFrame(
        {name: np.asarray(values, dtype=float).reshape(n) for name, values in out.items()},
        index=df.index,
    )