def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float).values
    return np.full(len(df), np.nan)


def _slot_map(df, base):
    prefix = base + "_s"
    out = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix) and c[len(prefix):].isdigit():
            out[int(c[len(prefix):])] = c
    return dict(sorted(out.items()))


def _safe_div(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    out = np.full(a.shape, np.nan)
    m = np.isfinite(a) & np.isfinite(b) & (b != 0)
    out[m] = a[m] / b[m]
    return out


def _intraseason_log_growth(df):
    s = _num(df, "mv_start_eur_s1")
    e = _num(df, "mv_end_eur_s1")
    out = np.full(len(df), np.nan)
    m = np.isfinite(s) & np.isfinite(e) & (s > 0) & (e > 0)
    out[m] = np.log(e[m] / s[m])
    return out


def _long_pass_accuracy_volume_weighted(df):
    acc_map = _slot_map(df, "Accurate long passes, %")
    vol_map = _slot_map(df, "Long passes per 90")
    n = len(df)
    num = np.zeros(n)
    den = np.zeros(n)
    for k in sorted(set(acc_map) & set(vol_map)):
        acc = _num(df, acc_map[k]) / 100.0
        vol = _num(df, vol_map[k])
        m = np.isfinite(acc) & np.isfinite(vol)
        num[m] += acc[m] * vol[m]
        den[m] += vol[m]
    out = np.full(n, np.nan)
    g = den > 0
    out[g] = 100.0 * num[g] / den[g]
    return out


def _defensive_duel_win_trend_slope(df):
    y_map = _slot_map(df, "Defensive duels won, %")
    n = len(df)
    cnt = np.zeros(n)
    sx = np.zeros(n)
    sy = np.zeros(n)
    sxy = np.zeros(n)
    sxx = np.zeros(n)
    for k, col in y_map.items():
        x = -float(k)
        y = _num(df, col)
        m = np.isfinite(y)
        cnt[m] += 1
        sx[m] += x
        sy[m] += y[m]
        sxy[m] += x * y[m]
        sxx[m] += x * x
    denom = cnt * sxx - sx ** 2
    numer = cnt * sxy - sx * sy
    out = np.full(n, np.nan)
    valid = (cnt >= 2) & (denom > 0)
    out[valid] = numer[valid] / denom[valid]
    return out


def _successful_defensive_actions_latest_zscore(df):
    base = "Successful defensive actions per 90"
    slot_map = _slot_map(df, base)
    n = len(df)
    cnt = np.zeros(n)
    s = np.zeros(n)
    ss = np.zeros(n)
    for _, col in slot_map.items():
        v = _num(df, col)
        m = np.isfinite(v)
        cnt[m] += 1
        s[m] += v[m]
        ss[m] += v[m] ** 2
    cur = _num(df, base + "_s1")
    mean = _safe_div(s, cnt)
    var = _safe_div(ss - cnt * np.nan_to_num(mean) ** 2, cnt - 1)
    var = np.maximum(var, 0.0)
    sd = np.sqrt(var)
    out = np.full(n, np.nan)
    valid = (cnt >= 3) & np.isfinite(cur) & np.isfinite(mean) & np.isfinite(sd) & (sd > 0)
    out[valid] = (cur[valid] - mean[valid]) / sd[valid]
    return out


def _aerial_wins_per90_career_mean(df):
    a_map = _slot_map(df, "Aerial duels per 90")
    b_map = _slot_map(df, "Aerial duels won, %")
    n = len(df)
    wsum = np.zeros(n)
    wcnt = np.zeros(n)
    for k in sorted(set(a_map) & set(b_map)):
        a = _num(df, a_map[k])
        b = _num(df, b_map[k])
        w = a * b / 100.0
        m = np.isfinite(w)
        wsum[m] += w[m]
        wcnt[m] += 1
    return _safe_div(wsum, wcnt)


def _paid_transfer_share_s1(df):
    return _safe_div(
        _num(df, "tm_prior_paid_transfer_count_s1"),
        _num(df, "tm_prior_move_count_s1"),
    )


def _injury_concentration_s1(df):
    return _safe_div(
        _num(df, "inj_max_days_s1"),
        _num(df, "inj_days_out_s1"),
    )


def _progressive_carry_to_pass_ratio_s1(df):
    return _safe_div(
        _num(df, "Progressive runs per 90_s1"),
        _num(df, "Progressive passes per 90_s1"),
    )


def derive_features(df):
    features = {
        "mv_intraseason_log_growth_s1": _intraseason_log_growth(df),
        "long_pass_accuracy_volume_weighted": _long_pass_accuracy_volume_weighted(df),
        "defensive_duel_win_trend_slope": _defensive_duel_win_trend_slope(df),
        "successful_defensive_actions_latest_zscore": _successful_defensive_actions_latest_zscore(df),
        "aerial_wins_per90_career_mean": _aerial_wins_per90_career_mean(df),
        "paid_transfer_share_s1": _paid_transfer_share_s1(df),
        "injury_concentration_s1": _injury_concentration_s1(df),
        "progressive_carry_to_pass_ratio_s1": _progressive_carry_to_pass_ratio_s1(df),
    }
    return pd.DataFrame(features, index=df.index)