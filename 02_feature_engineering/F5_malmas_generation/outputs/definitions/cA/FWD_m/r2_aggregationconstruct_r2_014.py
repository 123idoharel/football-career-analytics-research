def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, prefix, slots):
    cols = [f"{prefix}{k}" for k in slots]
    V = np.column_stack([_numeric_series(df, c).to_numpy() for c in cols])
    M = ~np.isnan(V)
    Vz = np.where(M, V, 0.0)
    return Vz, M


def _safe_ratio(num, den, add_eps=True):
    denom = den + 1e-6 if add_eps else den
    out = num / denom
    return out.where(np.isfinite(out))


def _safe_product(a, b):
    out = a * b
    return out.where(np.isfinite(out))


def _compute_club_tier_slope(df):
    slots = [1, 2, 3, 4, 5]
    V, M = _slot_matrix(df, "club_tier_s", slots)
    x = -np.array(slots, dtype=float)
    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)

    Xm = np.where(M, x[None, :], 0.0)
    mx = Xm.sum(axis=1) / n_safe
    my = V.sum(axis=1) / n_safe

    dx = np.where(M, x[None, :] - mx[:, None], 0.0)
    dy = np.where(M, V - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)

    valid = (n >= 2) & (var > 0)
    slope = np.where(valid, cov / np.where(var > 0, var, 1.0), np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _compute_defensive_dispersion(df):
    slots = [1, 2, 3, 4, 5]
    V, M = _slot_matrix(df, "Defensive duels won, %_s", slots)
    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)

    mean = V.sum(axis=1) / n_safe
    dev = np.where(M, V - mean[:, None], 0.0)
    ss = (dev * dev).sum(axis=1)

    valid = n >= 2
    std = np.sqrt(np.where(valid, ss / np.where(n > 1, n - 1, 1.0), np.nan))
    return pd.Series(std, index=df.index, dtype=float)


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # club_tier_trend_slope
    out["club_tier_trend_slope"] = _compute_club_tier_slope(df)

    # final_third_entry_share_s1
    ft = _numeric_series(df, "Passes to final third per 90_s1")
    pp = _numeric_series(df, "Passes per 90_s1")
    out["final_third_entry_share_s1"] = _safe_ratio(ft, pp)

    # minutes_availability_share_s1
    minutes = _numeric_series(df, "minutes_s1")
    matches = _numeric_series(df, "matches_s1")
    avail = matches * 90
    avail_ok = matches.where(matches != 0)
    out["minutes_availability_share_s1"] = _safe_ratio(
        minutes, avail_ok * 90
    )

    # offensive_duel_wins_per90_s1
    od = _numeric_series(df, "Offensive duels per 90_s1")
    odw = _numeric_series(df, "Offensive duels won, %_s1")
    out["offensive_duel_wins_per90_s1"] = _safe_product(od, odw / 100.0)

    # defensive_duel_success_dispersion
    out["defensive_duel_success_dispersion"] = _compute_defensive_dispersion(df)

    # mv_season_growth_ratio_s1
    mv_start = _numeric_series(df, "mv_start_eur_s1")
    mv_end = _numeric_series(df, "mv_end_eur_s1")
    mv_start_ok = mv_start.where(mv_start != 0)
    growth = _safe_ratio(mv_end, mv_start_ok) - 1.0
    out["mv_season_growth_ratio_s1"] = growth.where(np.isfinite(growth))

    # fee_retention_ratio_s1
    last_fee = _numeric_series(df, "tm_prior_last_paid_fee_eur_s1")
    max_fee = _numeric_series(df, "tm_prior_max_fee_eur_s1")
    out["fee_retention_ratio_s1"] = _safe_ratio(last_fee, max_fee)

    # paid_move_share_s1
    paid = _numeric_series(df, "tm_prior_paid_transfer_count_s1")
    moves = _numeric_series(df, "tm_prior_move_count_s1")
    out["paid_move_share_s1"] = _safe_ratio(paid, moves)

    return out