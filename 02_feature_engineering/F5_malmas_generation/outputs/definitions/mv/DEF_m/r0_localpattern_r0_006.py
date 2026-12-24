def _col_series(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _season_matrix(df, template):
    cols = [template.format(k) for k in range(1, 6)]
    if not _all_present(df, cols):
        return None
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in cols]
    )


def _masked_slope(Y, M):
    # Least-squares slope of Y against x = -k over valid slots (cov/var).
    n = Y.shape[0]
    x = -np.arange(1, 6, dtype=float)
    X = np.broadcast_to(x, Y.shape)
    cnt = M.sum(axis=1).astype(float)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    Xz = np.where(M, X, 0.0)
    Yz = np.where(M, Y, 0.0)
    mx = Xz.sum(axis=1) / safe_cnt
    my = Yz.sum(axis=1) / safe_cnt
    dx = np.where(M, X - mx[:, None], 0.0)
    dy = np.where(M, Yz - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)
    ok = (cnt >= 2) & (var > 0)
    var_safe = np.where(ok, var, 1.0)
    slope = np.where(ok, cov / var_safe, np.nan)
    return slope, cnt, my


def _feat_mv_log_growth(df):
    V = _season_matrix(df, "mv_season_end_eur_s{}")
    if V is None:
        return pd.Series(np.nan, index=df.index)
    n = V.shape[0]
    valid = np.isfinite(V) & (V > 0)
    cnt = valid.sum(axis=1)
    ks = np.arange(1, 6)
    kmax = np.where(valid, ks, 0).max(axis=1)
    idx = np.clip(kmax - 1, 0, 4)
    old = V[np.arange(n), idx]
    s1 = V[:, 0]
    ok = (cnt >= 2) & valid[:, 0] & (kmax >= 2)
    safe_s1 = np.where(ok, s1, 1.0)
    safe_old = np.where(ok, old, 1.0)
    denom = np.where(ok, kmax - 1, 1).astype(float)
    growth = np.where(ok, (np.log(safe_s1) - np.log(safe_old)) / denom, np.nan)
    return pd.Series(growth, index=df.index)


def _feat_defensive_slope(df):
    Y = _season_matrix(df, "Defensive duels won, %_s{}")
    if Y is None:
        return pd.Series(np.nan, index=df.index)
    M = np.isfinite(Y)
    slope, _, _ = _masked_slope(Y, M)
    return pd.Series(slope, index=df.index)


def _feat_defensive_instability(df):
    Y = _season_matrix(df, "Defensive duels won, %_s{}")
    if Y is None:
        return pd.Series(np.nan, index=df.index)
    M = np.isfinite(Y)
    cnt = M.sum(axis=1).astype(float)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    Yz = np.where(M, Y, 0.0)
    mean = Yz.sum(axis=1) / safe_cnt
    sq = np.where(M, (Yz - mean[:, None]) ** 2, 0.0)
    std = np.sqrt(sq.sum(axis=1) / safe_cnt)
    std = np.where(cnt >= 2, std, np.nan)
    return pd.Series(std, index=df.index)


def _feat_league_tier_step(df):
    t1 = _col_series(df, "tier_s1")
    t2 = _col_series(df, "tier_s2")
    if t1 is None or t2 is None:
        return pd.Series(np.nan, index=df.index)
    return t2 - t1


def _feat_club_standing_change(df):
    c1 = _col_series(df, "club_tier_s1")
    c2 = _col_series(df, "club_tier_s2")
    if c1 is None or c2 is None:
        return pd.Series(np.nan, index=df.index)
    return c2 - c1


def _feat_minutes_per_appearance(df):
    Mn = _season_matrix(df, "minutes_s{}")
    Mt = _season_matrix(df, "matches_s{}")
    if Mn is None or Mt is None:
        return pd.Series(np.nan, index=df.index)
    valid = np.isfinite(Mn) & np.isfinite(Mt) & (Mt > 0)
    cnt = valid.sum(axis=1).astype(float)
    safe_mt = np.where(valid, Mt, 1.0)
    ratio = np.where(valid, Mn / safe_mt, 0.0)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    mean = np.where(cnt >= 1, ratio.sum(axis=1) / safe_cnt, np.nan)
    return pd.Series(mean, index=df.index)


def _feat_minutes_trend(df):
    Mn = _season_matrix(df, "minutes_s{}")
    if Mn is None:
        return pd.Series(np.nan, index=df.index)
    M = np.isfinite(Mn)
    slope, cnt, my = _masked_slope(Mn, M)
    ok = (my > 0) & np.isfinite(slope)
    safe_my = np.where(ok, my, 1.0)
    out = np.where(ok, slope / safe_my, np.nan)
    return pd.Series(out, index=df.index)


def _feat_injury_mean(df):
    Y = _season_matrix(df, "inj_days_out_s{}")
    if Y is None:
        return pd.Series(np.nan, index=df.index)
    M = np.isfinite(Y)
    cnt = M.sum(axis=1).astype(float)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    Yz = np.where(M, Y, 0.0)
    mean = np.where(cnt >= 1, Yz.sum(axis=1) / safe_cnt, np.nan)
    return pd.Series(mean, index=df.index)


def _feat_interception_ratio(df):
    num = _col_series(df, "PAdj Interceptions_s1")
    den = _col_series(df, "Interceptions per 90_s1")
    if num is None or den is None:
        return pd.Series(np.nan, index=df.index)
    ratio = num / den.where(den != 0)
    return ratio


def _feat_aerial_weighted(df):
    W = _season_matrix(df, "Aerial duels per 90_s{}")
    Y = _season_matrix(df, "Aerial duels won, %_s{}")
    if W is None or Y is None:
        return pd.Series(np.nan, index=df.index)
    valid = np.isfinite(Y) & np.isfinite(W) & (W > 0)
    Wz = np.where(valid, W, 0.0)
    Yz = np.where(valid, Y, 0.0)
    sw = Wz.sum(axis=1)
    num = (Wz * Yz).sum(axis=1)
    ok = sw > 0
    result = np.where(ok, num / np.where(ok, sw, 1.0), np.nan)
    return pd.Series(result, index=df.index)


def derive_features(df):
    features = {
        "mv_log_growth_observed": _feat_mv_log_growth(df),
        "defensive_duel_win_slope": _feat_defensive_slope(df),
        "defensive_duel_win_instability": _feat_defensive_instability(df),
        "league_tier_step_recent": _feat_league_tier_step(df),
        "club_standing_change_recent": _feat_club_standing_change(df),
        "minutes_per_appearance_mean": _feat_minutes_per_appearance(df),
        "minutes_trend_observed": _feat_minutes_trend(df),
        "injury_days_mean_observed": _feat_injury_mean(df),
        "interception_context_ratio_s1": _feat_interception_ratio(df),
        "aerial_dominance_volume_weighted": _feat_aerial_weighted(df),
    }
    out = pd.DataFrame(
        {k: pd.Series(np.asarray(v, dtype=float), index=df.index) if not isinstance(v, pd.Series)
         else v.astype(float).reindex(df.index)
         for k, v in features.items()},
        index=df.index,
    )
    return out