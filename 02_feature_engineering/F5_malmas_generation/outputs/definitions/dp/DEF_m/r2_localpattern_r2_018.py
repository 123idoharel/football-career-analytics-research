def _slot_matrix(df, base):
    n = len(df)
    cols = []
    for k in range(1, 6):
        c = f"{base}_s{k}"
        if c in df.columns:
            cols.append(pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(n, np.nan))
    return np.column_stack(cols)


def _scalar_col(df, name):
    n = len(df)
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(n, np.nan)


def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def _safe_mean(values, mask):
    cnt = mask.sum(axis=1)
    total = np.where(mask, values, 0.0).sum(axis=1)
    out = np.full(values.shape[0], np.nan)
    np.divide(total, cnt, out=out, where=cnt > 0)
    return out, cnt


def derive_passing_features(df):
    n = len(df)
    idx = df.index
    result = {}

    VERT = "Accurate vertical passes, %"
    PASS = "Accurate passes, %"
    VP90 = "Vertical passes per 90_s1"
    P90 = "Passes per 90_s1"
    TIER1 = "club_tier_s1"
    TIERD = "club_tier_d"

    # ---- vertical pass accuracy features ----
    vert_cols = [f"{VERT}_s{k}" for k in range(1, 6)]
    if _has_all(df, vert_cols):
        V = _slot_matrix(df, VERT)
    else:
        V = np.full((n, 5), np.nan)
    m5 = ~np.isnan(V)

    # anomaly_s1
    s1 = V[:, 0]
    O = V[:, 1:]
    mO = ~np.isnan(O)
    meanO, cntO = _safe_mean(O, mO)
    mean_b = np.where(cntO > 0, meanO, 0.0)
    dev = np.where(mO, O - mean_b[:, None], 0.0)
    var = np.full(n, np.nan)
    np.divide((dev ** 2).sum(axis=1), cntO, out=var, where=cntO > 0)
    std = np.sqrt(var)
    valid = (~np.isnan(s1)) & (cntO >= 2) & np.isfinite(std) & (std > 0)
    anomaly = np.full(n, np.nan)
    anomaly[valid] = (s1[valid] - meanO[valid]) / std[valid]
    result["vertical_pass_accuracy_anomaly_s1"] = anomaly

    # observed mean over s1..s5
    meanAll, _ = _safe_mean(V, m5)
    result["vertical_pass_accuracy_observed_mean"] = meanAll

    # volume s1
    vp90 = _scalar_col(df, VP90)
    result["vertical_pass_completed_volume_s1"] = vp90 * s1 / 100.0

    # share of passing s1
    p90 = _scalar_col(df, P90)
    share = np.full(n, np.nan)
    ok = (~np.isnan(vp90)) & (~np.isnan(p90)) & (p90 != 0)
    share[ok] = vp90[ok] / p90[ok]
    result["vertical_pass_share_of_passing_s1"] = share

    # trend slope
    slope = np.full(n, np.nan)
    tvec = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    for i in range(n):
        obs = m5[i]
        if obs.sum() >= 2:
            slope[i] = np.polyfit(tvec[obs], V[i, obs], 1)[0]
    result["vertical_pass_accuracy_trend_slope"] = slope

    # peak gap s1
    peak = np.where(m5, V, -np.inf).max(axis=1)
    has_any = m5.sum(axis=1) > 0
    peak_gap = np.full(n, np.nan)
    ok = has_any & (~np.isnan(s1))
    peak_gap[ok] = s1[ok] - peak[ok]
    result["vertical_pass_accuracy_peak_gap_s1"] = peak_gap

    # ---- pass accuracy recent vs history ----
    pass_cols = [f"{PASS}_s{k}" for k in range(1, 6)]
    if _has_all(df, pass_cols):
        P = _slot_matrix(df, PASS)
    else:
        P = np.full((n, 5), np.nan)
    p1 = P[:, 0]
    PO = P[:, 1:]
    mPO = ~np.isnan(PO)
    meanPO, cntPO = _safe_mean(PO, mPO)
    gap = np.full(n, np.nan)
    ok = (~np.isnan(p1)) & (cntPO > 0)
    gap[ok] = p1[ok] - meanPO[ok]
    result["pass_accuracy_recent_vs_history_gap"] = gap

    # ---- club tier step x pass accuracy ----
    t1 = _scalar_col(df, TIER1)
    td = _scalar_col(df, TIERD)
    result["club_tier_step_x_pass_accuracy_s1"] = (t1 - td) * p1 / 100.0

    out = pd.DataFrame(result, index=idx)
    return out