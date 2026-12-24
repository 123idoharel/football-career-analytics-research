SLOTS = np.array([1, 2, 3, 4, 5])


def _matrix(df, base):
    cols = [f"{base}_s{k}" for k in SLOTS]
    if not all(c in df.columns for c in cols):
        return None
    return df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)


def _per_row_stat(n, M, fn, min_n):
    out = np.full(n, np.nan)
    if M is None:
        return out
    for i in range(n):
        row = M[i]
        mask = ~np.isnan(row)
        if mask.sum() < min_n:
            continue
        out[i] = fn(row[mask], SLOTS[mask])
    return out


def _slope(vals, slots):
    t = -slots.astype(float)
    return float(np.polyfit(t, vals, 1)[0])


def _sample_std(vals, slots):
    return float(np.std(vals, ddof=1))


def _mean(vals, slots):
    return float(np.mean(vals))


def _endpoint_trajectory(M, n, log_ratio=False):
    """Oldest observed value minus most recent (s1) value, or log growth if log_ratio."""
    out = np.full(n, np.nan)
    if M is None:
        return out
    for i in range(n):
        row = M[i]
        idx = np.where(~np.isnan(row))[0]
        if len(idx) < 2:
            continue
        recent = row[0]
        oldest = row[idx.max()]
        if np.isnan(recent):
            continue
        if log_ratio:
            if recent > 0 and oldest > 0:
                out[i] = np.log(recent) - np.log(oldest)
        else:
            out[i] = oldest - recent
    return out


def _foul_per_duel_mean(df, n):
    out = np.full(n, np.nan)
    fouls = _matrix(df, "Fouls per 90")
    duels = _matrix(df, "Defensive duels per 90")
    if fouls is None or duels is None:
        return out
    for i in range(n):
        f = fouls[i]
        d = duels[i]
        valid = ~np.isnan(f) & ~np.isnan(d)
        valid_idx = np.where(valid)[0]
        if len(valid_idx) == 0:
            continue
        positive = d[valid_idx] > 0
        use = valid_idx[positive]
        if len(use) == 0:
            continue
        out[i] = float(np.mean(f[use] / d[use]))
    return out


def _pass_security_recent_vs_history(df, n):
    out = np.full(n, np.nan)
    M = _matrix(df, "Accurate passes, %")
    if M is None:
        return out
    for i in range(n):
        row = M[i]
        recent = row[0]
        older = row[1:]
        older_valid = older[~np.isnan(older)]
        if np.isnan(recent) or len(older_valid) == 0:
            continue
        out[i] = float(recent - np.mean(older_valid))
    return out


def build_derived_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    duel_M = _matrix(df, "Defensive duels won, %")
    out["def_duel_win_trend_slope"] = _per_row_stat(n, duel_M, _slope, 2)
    out["def_duel_win_volatility"] = _per_row_stat(n, duel_M, _sample_std, 2)

    out["adj_interception_mean"] = _per_row_stat(
        n, _matrix(df, "PAdj Interceptions"), _mean, 1
    )

    out["foul_per_defensive_duel_mean"] = _foul_per_duel_mean(df, n)

    tier_M = _matrix(df, "tier")
    out["league_tier_trajectory"] = _endpoint_trajectory(tier_M, n, log_ratio=False)

    mv_M = _matrix(df, "mv_start_eur")
    out["market_value_log_growth"] = _endpoint_trajectory(mv_M, n, log_ratio=True)

    out["pass_security_recent_vs_history"] = _pass_security_recent_vs_history(df, n)

    club_M = _matrix(df, "club_tier")
    out["club_tier_trajectory"] = _endpoint_trajectory(club_M, n, log_ratio=False)

    out["progressive_runs_mean"] = _per_row_stat(
        n, _matrix(df, "Progressive runs per 90"), _mean, 1
    )

    out["minutes_played_mean"] = _per_row_stat(
        n, _matrix(df, "minutes"), _mean, 1
    )

    return out