def _slot_map(df, base):
    """Return {slot_index: column_name} for '<base>_s<k>' columns present in df.
    Falls back to the bare '<base>' column as slot 1. Empty dict if absent."""
    found = {}
    prefix = base + "_s"
    for col in df.columns:
        if isinstance(col, str) and col.startswith(prefix):
            suffix = col[len(prefix):]
            if suffix.isdigit():
                found[int(suffix)] = col
    if not found and base in df.columns:
        found[1] = base
    return found


def _slot_values(df, base, slot_map):
    """Numeric float array of shape (n,) for slot k of base, NaN where missing."""
    col = slot_map[base_key] if False else None
    return None


def _get_matrix(df, base, ks):
    """Stack numeric values for given slots of base into an (n, len(ks)) float array."""
    n = len(df)
    smap = _slot_map(df, base)
    M = np.full((n, len(ks)), np.nan, dtype=float)
    for j, k in enumerate(ks):
        if k in smap:
            M[:, j] = pd.to_numeric(df[smap[k]], errors="coerce").to_numpy(dtype=float)
    return M


def _available_slots(df, base):
    return sorted(_slot_map(df, base).keys())


def _shared_slots(df, base_a, base_b):
    return sorted(set(_available_slots(df, base_a)) & set(_available_slots(df, base_b)))


def _pair_product_mean(df, base_a, base_b):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _shared_slots(df, base_a, base_b)
    if not ks:
        return out
    A = _get_matrix(df, base_a, ks)
    B = _get_matrix(df, base_b, ks)
    P = A * B / 100.0
    valid = ~np.isnan(P)
    cnt = valid.sum(axis=1)
    total = np.where(valid, P, 0.0).sum(axis=1)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def _volume_weighted_success(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _shared_slots(df, "Offensive duels per 90", "Offensive duels won, %")
    if not ks:
        return out
    V = _get_matrix(df, "Offensive duels per 90", ks)
    W = _get_matrix(df, "Offensive duels won, %", ks)
    both = ~np.isnan(V) & ~np.isnan(W)
    num = np.where(both, V * W / 100.0, 0.0).sum(axis=1)
    den = np.where(both, V, 0.0).sum(axis=1)
    ok = den > 0
    out[ok] = num[ok] / den[ok]
    return out


def _shot_quality_ratio(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _shared_slots(df, "xG per 90", "Shots per 90")
    if not ks:
        return out
    X = _get_matrix(df, "xG per 90", ks)
    Y = _get_matrix(df, "Shots per 90", ks)
    both = ~np.isnan(X) & ~np.isnan(Y)
    cnt = both.sum(axis=1)
    sx = np.where(both, X, 0.0).sum(axis=1)
    sy = np.where(both, Y, 0.0).sum(axis=1)
    ok = cnt > 0
    mx = np.zeros(n)
    my = np.zeros(n)
    mx[ok] = sx[ok] / cnt[ok]
    my[ok] = sy[ok] / cnt[ok]
    valid = ok & (my > 0)
    out[valid] = mx[valid] / my[valid]
    return out


def _nonpenalty_goal_cv(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _available_slots(df, "Non-penalty goals per 90")
    if not ks:
        return out
    M = _get_matrix(df, "Non-penalty goals per 90", ks)
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    mean = np.zeros(n)
    ok = cnt > 0
    mean[ok] = total[ok] / cnt[ok]
    dev = np.where(valid, M - mean[:, None], 0.0)
    ok2 = cnt >= 2
    var = np.zeros(n)
    var[ok2] = (dev[ok2] ** 2).sum(axis=1) / (cnt[ok2] - 1.0)
    valid_out = ok2 & (mean > 0)
    out[valid_out] = np.sqrt(var[valid_out]) / mean[valid_out]
    return out


def _trend_slope(df, base):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _available_slots(df, base)
    if len(ks) < 2:
        return out
    M = _get_matrix(df, base, ks)
    t_all = -np.array(ks, dtype=float)
    for i in range(n):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _head_goal_share(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _shared_slots(df, "Head goals per 90", "Goals per 90")
    if not ks:
        return out
    H = _get_matrix(df, "Head goals per 90", ks)
    G = _get_matrix(df, "Goals per 90", ks)
    both = ~np.isnan(H) & ~np.isnan(G)
    hs = np.where(both, H, 0.0).sum(axis=1)
    gs = np.where(both, G, 0.0).sum(axis=1)
    ok = gs > 0
    out[ok] = hs[ok] / gs[ok]
    return out


def _shots_peak_decline_gap(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _available_slots(df, "Shots per 90")
    if 1 not in ks:
        return out
    M = _get_matrix(df, "Shots per 90", ks)
    has_any = ~np.all(np.isnan(M), axis=1)
    peak = np.full(n, np.nan)
    peak[has_any] = np.nanmax(M[has_any], axis=1)
    s1 = M[:, ks.index(1)]
    valid = has_any & ~np.isnan(s1)
    out[valid] = peak[valid] - s1[valid]
    return out


def _xa_recent_vs_history(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    ks = _available_slots(df, "xA per 90")
    if 1 not in ks:
        return out
    older_ks = [k for k in (2, 3, 4, 5) if k in ks]
    if not older_ks:
        return out
    M_old = _get_matrix(df, "xA per 90", older_ks)
    s1 = _get_matrix(df, "xA per 90", [1])[:, 0]
    valid = ~np.isnan(M_old)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M_old, 0.0).sum(axis=1)
    ok = ~np.isnan(s1) & (cnt > 0)
    mean_old = np.zeros(n)
    mean_old[ok] = total[ok] / cnt[ok]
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
        "box_touch_trend_slope": _trend_slope(df, "Touches in box per 90"),
        "progressive_runs_trend_slope": _trend_slope(df, "Progressive runs per 90"),
        "head_goal_share_career": _head_goal_share(df),
        "shots_peak_decline_gap": _shots_peak_decline_gap(df),
        "xa_recent_vs_history_delta": _xa_recent_vs_history(df),
    }
    return pd.DataFrame(
        {name: np.asarray(v, dtype=float).reshape(n) for name, v in feats.items()},
        index=df.index,
    )