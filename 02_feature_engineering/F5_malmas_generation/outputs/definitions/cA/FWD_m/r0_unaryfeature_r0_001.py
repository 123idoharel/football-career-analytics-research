SLOTS = [1, 2, 3, 4, 5]


def _slot_matrix(df, base):
    n = len(df)
    vals = np.full((n, len(SLOTS)), np.nan, dtype=float)
    for j, k in enumerate(SLOTS):
        col = f"{base}_s{k}"
        if col not in df.columns:
            continue
        v = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        avail_col = f"avail_{base}_s{k}"
        if avail_col in df.columns:
            a = df[avail_col].fillna(False).astype(bool).to_numpy()
        else:
            a = np.ones(n, dtype=bool)
        ok = a & ~np.isnan(v)
        vals[:, j] = np.where(ok, v, np.nan)
    return vals


def _count(vals):
    return (~np.isnan(vals)).sum(axis=1).astype(float)


def _mean(vals, min_slots=1):
    m = ~np.isnan(vals)
    c = m.sum(axis=1).astype(float)
    s = np.where(m, vals, 0.0).sum(axis=1)
    out = np.full(vals.shape[0], np.nan)
    np.divide(s, c, out=out, where=c >= min_slots)
    return out


def _std(vals, min_slots=2):
    m = ~np.isnan(vals)
    c = m.sum(axis=1).astype(float)
    mu = _mean(vals, 1)
    dev = np.where(m, vals - np.where(np.isnan(mu), 0.0, mu)[:, None], 0.0)
    ss = (dev * dev).sum(axis=1)
    out = np.full(vals.shape[0], np.nan)
    np.divide(ss, c - 1, out=out, where=c >= max(min_slots, 2))
    return np.sqrt(out)


def _slope(vals, min_slots=2):
    n = vals.shape[0]
    x = -np.array(SLOTS, dtype=float)
    m = ~np.isnan(vals)
    c = m.sum(axis=1).astype(float)
    y = np.where(m, vals, 0.0)
    xm = np.where(m, x[None, :], 0.0)
    Sx = xm.sum(axis=1)
    Sy = y.sum(axis=1)
    Sxy = (xm * y).sum(axis=1)
    Sxx = (xm * xm).sum(axis=1)
    denom = c * Sxx - Sx ** 2
    valid = (c >= min_slots) & (denom != 0)
    safe_denom = np.where(valid, denom, 1.0)
    num = c * Sxy - Sx * Sy
    out = np.full(n, np.nan)
    np.divide(num, safe_denom, out=out, where=valid)
    return out


def derive_features(df):
    idx = df.index
    out = {}

    vals = _slot_matrix(df, "Goal conversion, %")
    out["goal_conversion_trend_slope"] = _slope(vals, 2)
    out["goal_conversion_career_mean"] = _mean(vals, 1)

    vals = _slot_matrix(df, "Shots on target, %")
    out["shots_on_target_pct_consistency"] = _std(vals, 2)

    vals = _slot_matrix(df, "Successful dribbles, %")
    out["successful_dribbles_pct_consistency"] = _std(vals, 2)

    vals = _slot_matrix(df, "Offensive duels won, %")
    s1 = vals[:, 0]
    older = vals[:, 1:]
    older_m = ~np.isnan(older)
    older_c = older_m.sum(axis=1).astype(float)
    older_s = np.where(older_m, older, 0.0).sum(axis=1)
    older_mean = np.full(vals.shape[0], np.nan)
    np.divide(older_s, older_c, out=older_mean, where=older_c > 0)
    diff = np.full(vals.shape[0], np.nan)
    valid = ~np.isnan(s1) & (older_c > 0)
    np.subtract(s1, np.where(valid, older_mean, 0.0), out=diff, where=valid)
    out["offensive_duels_won_recent_vs_career"] = diff

    vals = _slot_matrix(df, "Dribbles per 90")
    out["dribbles_per90_trend_slope"] = _slope(vals, 2)

    vals = _slot_matrix(df, "Touches in box per 90")
    out["touches_in_box_career_mean"] = _mean(vals, 1)

    vals = _slot_matrix(df, "tier")
    M = _mean(vals, 2)
    t1 = vals[:, 0]
    shift = np.full(vals.shape[0], np.nan)
    valid = ~np.isnan(t1) & ~np.isnan(M)
    np.subtract(M, np.where(valid, t1, 0.0), out=shift, where=valid)
    out["tier_recent_vs_history_shift"] = shift

    vals = _slot_matrix(df, "minutes")
    out["minutes_career_mean_workload"] = _mean(vals, 1)

    return pd.DataFrame(out, index=idx, dtype=float)