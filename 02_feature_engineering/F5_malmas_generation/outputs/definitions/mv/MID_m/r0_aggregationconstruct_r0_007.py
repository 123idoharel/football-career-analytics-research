def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def _vec(df, col):
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _mat(df, fmt, ks=range(1, 6)):
    n = len(df)
    cols = []
    for k in ks:
        name = fmt.format(k)
        if name in df.columns:
            cols.append(_vec(df, name))
        else:
            cols.append(np.full(n, np.nan))
    return np.column_stack(cols) if cols else np.empty((n, 0))


def _safe_div(a, b):
    a, b = np.broadcast_arrays(np.asarray(a, dtype=float), np.asarray(b, dtype=float))
    out = np.full(a.shape, np.nan)
    ok = (b != 0) & ~np.isnan(a) & ~np.isnan(b)
    out[ok] = a[ok] / b[ok]
    return out


def _masked_mean(M):
    c = (~np.isnan(M)).sum(axis=1).astype(float)
    s = np.nansum(M, axis=1)
    return _safe_div(s, c)


def _prog_pass_trend_slope(df):
    M = _mat(df, "Progressive passes per 90_s{}")
    t = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        row = M[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            out[i] = float(np.polyfit(t[mask], row[mask], 1)[0])
    return out


def _tier_move_recent_vs_history(df):
    M = _mat(df, "tier_s{}")
    s1 = M[:, 0]
    H = _masked_mean(M[:, 1:])
    return s1 - H


def _in_season_mv_growth_log(df):
    start = _vec(df, "mv_season_start_eur_s1")
    end = _vec(df, "mv_season_end_eur_s1")
    valid = (start > 0) & (end > 0)
    s = np.where(valid, start, 1.0)
    e = np.where(valid, end, 1.0)
    return np.where(valid, np.log(e / s), np.nan)


def _pass_accuracy_consistency_cv(df):
    M = _mat(df, "Accurate passes, %_s{}")
    c = (~np.isnan(M)).sum(axis=1).astype(float)
    m = _masked_mean(M)
    dev = M - m[:, None]
    ss = np.nansum(dev ** 2, axis=1)
    sd = np.sqrt(_safe_div(ss, c - 1))
    sd = np.where(c >= 2, sd, np.nan)
    return _safe_div(sd, m)


def _career_injury_burden_share(df):
    I = _mat(df, "inj_days_out_s{}")
    D = np.nansum(I, axis=1)
    Y = (~np.isnan(I)).sum(axis=1).astype(float)
    avg = _safe_div(D, Y)
    return _safe_div(avg, np.full(I.shape[0], 365.0))


def _recent_minutes_vs_history_ratio(df):
    Mi = _mat(df, "minutes_s{}")
    m1 = Mi[:, 0]
    mh = _masked_mean(Mi[:, 1:])
    return _safe_div(m1, mh)


def _weighted_success_rate(df, pct_fmt, vol_fmt):
    S = _mat(df, pct_fmt)
    D = _mat(df, vol_fmt)
    both = ~np.isnan(S) & ~np.isnan(D)
    W = np.nansum(np.where(both, D, 0.0), axis=1)
    num = np.nansum(np.where(both, S * D, 0.0), axis=1)
    return _safe_div(num, W)


def _dribble_success_volume_weighted(df):
    return _weighted_success_rate(df, "Successful dribbles, %_s{}", "Dribbles per 90_s{}")


def _xa_per_key_pass_s1(df):
    xa = _vec(df, "xA per 90_s1")
    kp = _vec(df, "Key passes per 90_s1")
    out = _safe_div(xa, kp)
    return np.where(kp > 0, out, np.nan)


def _defensive_duel_success_volume_weighted(df):
    return _weighted_success_rate(df, "Defensive duels won, %_s{}", "Defensive duels per 90_s{}")


def _career_moves_per_career_year(df):
    tm = _vec(df, "tm_prior_move_count_s1")
    age = _vec(df, "age_s1")
    denom = age - 16
    out = _safe_div(tm, denom)
    return np.where(denom > 0, out, np.nan)


def derive_features(df):
    n = len(df)
    specs = [
        ("prog_pass_trend_slope",
         [f"Progressive passes per 90_s{k}" for k in range(1, 6)],
         _prog_pass_trend_slope),
        ("tier_move_recent_vs_history",
         [f"tier_s{k}" for k in range(1, 6)],
         _tier_move_recent_vs_history),
        ("in_season_mv_growth_log",
         ["mv_season_start_eur_s1", "mv_season_end_eur_s1"],
         _in_season_mv_growth_log),
        ("pass_accuracy_consistency_cv",
         [f"Accurate passes, %_s{k}" for k in range(1, 6)],
         _pass_accuracy_consistency_cv),
        ("career_injury_burden_share",
         [f"inj_days_out_s{k}" for k in range(1, 6)],
         _career_injury_burden_share),
        ("recent_minutes_vs_history_ratio",
         [f"minutes_s{k}" for k in range(1, 6)],
         _recent_minutes_vs_history_ratio),
        ("dribble_success_volume_weighted",
         [f"Successful dribbles, %_s{k}" for k in range(1, 6)]
         + [f"Dribbles per 90_s{k}" for k in range(1, 6)],
         _dribble_success_volume_weighted),
        ("xa_per_key_pass_s1",
         ["xA per 90_s1", "Key passes per 90_s1"],
         _xa_per_key_pass_s1),
        ("defensive_duel_success_volume_weighted",
         [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
         + [f"Defensive duels per 90_s{k}" for k in range(1, 6)],
         _defensive_duel_success_volume_weighted),
        ("career_moves_per_career_year",
         ["tm_prior_move_count_s1", "age_s1"],
         _career_moves_per_career_year),
    ]

    result = {}
    for name, cols, fn in specs:
        if n > 0 and _has_all(df, cols):
            values = np.asarray(fn(df), dtype=float)
        else:
            values = np.full(n, np.nan)
        result[name] = values

    return pd.DataFrame(result, index=df.index)