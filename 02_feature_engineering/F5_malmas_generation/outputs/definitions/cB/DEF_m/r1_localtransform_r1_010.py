def _num_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_col(df, name):
    return pd.Series(np.full(len(df), np.nan), index=df.index, name=name)


def _aerial_win_volume_weighted(df):
    n = len(df)
    won_sum = np.zeros(n)
    duel_sum = np.zeros(n)
    any_slot = False
    for k in range(1, 6):
        d = _num_series(df, f"Aerial duels per 90_s{k}")
        p = _num_series(df, f"Aerial duels won, %_s{k}")
        if d is None or p is None:
            continue
        any_slot = True
        dv = d.to_numpy()
        pv = p.to_numpy()
        m = np.isfinite(dv) & np.isfinite(pv)
        won_sum += np.where(m, dv * pv / 100.0, 0.0)
        duel_sum += np.where(m, dv, 0.0)
    out = np.full(n, np.nan)
    if any_slot:
        ok = duel_sum > 0
        out[ok] = 100.0 * won_sum[ok] / duel_sum[ok]
    return pd.Series(out, index=df.index)


def _defensive_action_per_duel(df):
    n = len(df)
    succ_sum = np.zeros(n)
    duel_sum = np.zeros(n)
    any_slot = False
    for k in range(1, 6):
        s = _num_series(df, f"Successful defensive actions per 90_s{k}")
        d = _num_series(df, f"Defensive duels per 90_s{k}")
        if s is None or d is None:
            continue
        any_slot = True
        sv = s.to_numpy()
        dv = d.to_numpy()
        m = np.isfinite(sv) & np.isfinite(dv)
        succ_sum += np.where(m, sv, 0.0)
        duel_sum += np.where(m, dv, 0.0)
    out = np.full(n, np.nan)
    if any_slot:
        ok = duel_sum > 0
        out[ok] = succ_sum[ok] / duel_sum[ok]
    return pd.Series(out, index=df.index)


def _availability_ratio(df):
    n = len(df)
    min_sum = np.zeros(n)
    inj_sum = np.zeros(n)
    any_slot = False
    for k in range(1, 6):
        mi = _num_series(df, f"minutes_s{k}")
        ij = _num_series(df, f"inj_days_out_s{k}")
        if mi is None or ij is None:
            continue
        any_slot = True
        mv = mi.to_numpy()
        iv = ij.to_numpy()
        m = np.isfinite(mv) & np.isfinite(iv)
        min_sum += np.where(m, mv, 0.0)
        inj_sum += np.where(m, iv, 0.0)
    out = np.full(n, np.nan)
    if any_slot:
        den = min_sum + inj_sum
        ok = den > 0
        out[ok] = min_sum[ok] / den[ok]
    return pd.Series(out, index=df.index)


def _long_pass_share(df):
    n = len(df)
    long_sum = np.zeros(n)
    pass_sum = np.zeros(n)
    any_slot = False
    for k in range(1, 6):
        lp = _num_series(df, f"Long passes per 90_s{k}")
        pp = _num_series(df, f"Passes per 90_s{k}")
        if lp is None or pp is None:
            continue
        any_slot = True
        lv = lp.to_numpy()
        pv = pp.to_numpy()
        m = np.isfinite(lv) & np.isfinite(pv) & (pv > 0)
        long_sum += np.where(m, lv, 0.0)
        pass_sum += np.where(m, pv, 0.0)
    out = np.full(n, np.nan)
    if any_slot:
        ok = pass_sum > 0
        out[ok] = long_sum[ok] / pass_sum[ok]
    return pd.Series(out, index=df.index)


def _progressive_pass_accuracy(df):
    n = len(df)
    completed_sum = np.zeros(n)
    rate_sum = np.zeros(n)
    any_slot = False
    for k in range(1, 6):
        r = _num_series(df, f"Progressive passes per 90_s{k}")
        p = _num_series(df, f"Accurate progressive passes, %_s{k}")
        if r is None or p is None:
            continue
        any_slot = True
        rv = r.to_numpy()
        pv = p.to_numpy()
        m = np.isfinite(rv) & np.isfinite(pv)
        completed_sum += np.where(m, rv * pv / 100.0, 0.0)
        rate_sum += np.where(m, rv, 0.0)
    out = np.full(n, np.nan)
    if any_slot:
        ok = rate_sum > 0
        out[ok] = 100.0 * completed_sum[ok] / rate_sum[ok]
    return pd.Series(out, index=df.index)


def _interceptions_tier_weighted_latest(df):
    i1 = _num_series(df, "Interceptions per 90_s1")
    t1 = _num_series(df, "tier_s1")
    if i1 is None or t1 is None:
        return _nan_col(df, "interceptions_tier_weighted_latest")
    return (i1 * (9.0 - t1)).rename("interceptions_tier_weighted_latest")


def _defensive_action_slope(df):
    n = len(df)
    cnt = np.zeros(n)
    sx = np.zeros(n)
    sy = np.zeros(n)
    sxx = np.zeros(n)
    sxy = np.zeros(n)
    any_slot = False
    for k in range(1, 6):
        s = _num_series(df, f"Successful defensive actions per 90_s{k}")
        if s is None:
            continue
        any_slot = True
        yv = s.to_numpy()
        m = np.isfinite(yv).astype(float)
        x = -float(k)
        yv0 = np.where(m > 0, yv, 0.0)
        cnt += m
        sx += m * x
        sy += yv0
        sxx += m * x * x
        sxy += m * x * yv0
    out = np.full(n, np.nan)
    if any_slot:
        denom = cnt * sxx - sx * sx
        ok = (cnt >= 2) & (np.abs(denom) > 1e-12)
        out[ok] = (cnt[ok] * sxy[ok] - sx[ok] * sy[ok]) / denom[ok]
    return pd.Series(out, index=df.index)


def _paid_transfer_share(df):
    paid = _num_series(df, "tm_prior_paid_transfer_count_s1")
    moves = _num_series(df, "tm_prior_move_count_s1")
    if paid is None or moves is None:
        return _nan_col(df, "paid_transfer_share_of_moves")
    pv = paid.to_numpy()
    mv = moves.to_numpy()
    out = np.full(len(df), np.nan)
    ok = np.isfinite(pv) & np.isfinite(mv) & (mv > 0)
    out[ok] = pv[ok] / mv[ok]
    return pd.Series(out, index=df.index)


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["aerial_win_volume_weighted_career"] = _aerial_win_volume_weighted(df)
    result["defensive_action_per_duel_career"] = _defensive_action_per_duel(df)
    result["availability_ratio_career"] = _availability_ratio(df)
    result["long_pass_share_career"] = _long_pass_share(df)
    result["progressive_pass_accuracy_volume_weighted"] = _progressive_pass_accuracy(df)
    result["interceptions_tier_weighted_latest"] = _interceptions_tier_weighted_latest(df)
    result["defensive_action_slope_observed"] = _defensive_action_slope(df)
    result["paid_transfer_share_of_moves"] = _paid_transfer_share(df)
    return result