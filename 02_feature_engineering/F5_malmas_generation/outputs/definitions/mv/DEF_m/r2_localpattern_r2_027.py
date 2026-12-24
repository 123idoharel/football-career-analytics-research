def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_col(df, name):
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _pooled_def_duel_win_rate_minutes_weighted(df):
    seasons = range(1, 6)
    req = []
    for k in seasons:
        req += [f"Defensive duels per 90_s{k}", f"Defensive duels won, %_s{k}", f"minutes_s{k}"]
    if not _has_columns(df, req):
        return _nan_series(df)

    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    for k in seasons:
        dpr = _numeric_col(df, f"Defensive duels per 90_s{k}")
        pct = _numeric_col(df, f"Defensive duels won, %_s{k}")
        mins = _numeric_col(df, f"minutes_s{k}")
        obs = dpr.notna() & pct.notna() & mins.notna()
        duels = (dpr * mins / 90.0).where(obs, 0.0)
        won = (duels * pct / 100.0).where(obs, 0.0)
        den = den + duels
        num = num + won

    result = _nan_series(df)
    mask = den > 0
    result[mask] = num[mask] / den[mask]
    return result


def _final_third_penetration_share_mean(df):
    seasons = range(1, 6)
    req = []
    for k in seasons:
        req += [f"Passes to final third per 90_s{k}", f"Passes per 90_s{k}"]
    if not _has_columns(df, req):
        return _nan_series(df)

    ratios = []
    for k in seasons:
        ftp = _numeric_col(df, f"Passes to final third per 90_s{k}")
        pas = _numeric_col(df, f"Passes per 90_s{k}")
        safe_pas = pas.where(pas > 0)
        r = ftp / safe_pas
        r = r.where(ftp.notna() & (pas > 0))
        ratios.append(r)
    return pd.concat(ratios, axis=1).mean(axis=1, skipna=True)


def _injury_days_trend_slope(df):
    seasons = list(range(1, 6))
    req = [f"inj_days_out_s{k}" for k in seasons]
    if not _has_columns(df, req):
        return _nan_series(df)

    Y = np.column_stack([_numeric_col(df, c).to_numpy() for c in req])
    n = Y.shape[0]
    M = ~np.isnan(Y)
    finite = np.isfinite(Y)
    bad = np.any(M & ~finite, axis=1)

    X = -np.arange(1, 6, dtype=float)
    Xm = np.broadcast_to(X, (n, 5))
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)

    Yz = np.where(M & finite, Y, 0.0)
    xbar = np.where(M, Xm, 0.0).sum(axis=1) / cnt_safe
    ybar = Yz.sum(axis=1) / cnt_safe

    dx = np.where(M, Xm - xbar[:, None], 0.0)
    dy = np.where(M, Yz - ybar[:, None], 0.0)
    num = (dx * dy).sum(axis=1)
    den = (dx * dx).sum(axis=1)

    valid = (cnt >= 2) & (~bad) & (den > 0)
    slope = np.full(n, np.nan)
    den_safe = np.where(valid, den, 1.0)
    slope[valid] = (num / den_safe)[valid]
    return pd.Series(slope, index=df.index, dtype=float)


def _attacking_duel_volume_success_s1(df):
    req = ["Offensive duels per 90_s1", "Offensive duels won, %_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    a = _numeric_col(df, req[0])
    b = _numeric_col(df, req[1])
    return a * b / 100.0


def _xg_threat_mean_observed(df):
    req = [f"xG per 90_s{k}" for k in range(1, 6)]
    if not _has_columns(df, req):
        return _nan_series(df)
    cols = [_numeric_col(df, c) for c in req]
    return pd.concat(cols, axis=1).mean(axis=1, skipna=True)


def _log_mv_per_minute_s1(df):
    req = ["mv_season_end_eur_s1", "minutes_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    mv = _numeric_col(df, req[0])
    mins = _numeric_col(df, req[1])
    valid = (mv > 0) & (mins > 0)
    ratio = mv.where(valid) / mins.where(valid)
    return pd.Series(np.log(ratio.where(valid)), index=df.index, dtype=float)


def _age_peak_window_flag_s1(df):
    req = ["age_s1"]
    if not _has_columns(df, req):
        return _nan_series(df)
    age = _numeric_col(df, "age_s1")
    in_window = ((age >= 24) & (age <= 29)).astype(float)
    return in_window.where(age.notna(), np.nan)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["pooled_def_duel_win_rate_minutes_weighted"] = _pooled_def_duel_win_rate_minutes_weighted(df)
    out["final_third_penetration_share_mean"] = _final_third_penetration_share_mean(df)
    out["injury_days_trend_slope"] = _injury_days_trend_slope(df)
    out["attacking_duel_volume_success_s1"] = _attacking_duel_volume_success_s1(df)
    out["xg_threat_mean_observed"] = _xg_threat_mean_observed(df)
    out["log_mv_per_minute_s1"] = _log_mv_per_minute_s1(df)
    out["age_peak_window_flag_s1"] = _age_peak_window_flag_s1(df)
    return out