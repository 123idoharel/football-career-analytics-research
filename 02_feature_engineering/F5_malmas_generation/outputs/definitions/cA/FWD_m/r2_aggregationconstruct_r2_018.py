def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, prefix, slots):
    present = [k for k in slots if f"{prefix}{k}" in df.columns]
    if not present:
        return None, None, []
    V = np.column_stack([_num(df, f"{prefix}{k}").to_numpy() for k in present])
    M = ~np.isnan(V)
    Vz = np.where(M, V, 0.0)
    return Vz, M, present


def _compute_club_tier_slope(df, index):
    slots = [1, 2, 3, 4, 5]
    V, M, present = _slot_matrix(df, "club_tier_s", slots)
    if V is None:
        return pd.Series(np.nan, index=index, dtype=float)

    x = -np.array(present, dtype=float)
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
    return pd.Series(slope, index=index, dtype=float)


def _compute_defensive_dispersion(df, index):
    slots = [1, 2, 3, 4, 5]
    V, M, present = _slot_matrix(df, "Defensive duels won, %_s", slots)
    if V is None:
        return pd.Series(np.nan, index=index, dtype=float)

    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)

    mean = V.sum(axis=1) / n_safe
    dev = np.where(M, V - mean[:, None], 0.0)
    ss = (dev * dev).sum(axis=1)

    valid = n >= 2
    std = np.sqrt(np.where(valid, ss / np.where(n > 1, n - 1, 1.0), np.nan))
    return pd.Series(std, index=index, dtype=float)


def generate_derived_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    # club_tier_trend_slope
    if any(f"club_tier_s{k}" in df.columns for k in range(1, 6)):
        out["club_tier_trend_slope"] = _compute_club_tier_slope(df, index)

    # final_third_entry_share_s1
    if _has_columns(df, ["Passes to final third per 90_s1", "Passes per 90_s1"]):
        ft = _num(df, "Passes to final third per 90_s1")
        pp = _num(df, "Passes per 90_s1")
        out["final_third_entry_share_s1"] = ft / (pp + 1e-6)

    # minutes_availability_share_s1
    if _has_columns(df, ["minutes_s1", "matches_s1"]):
        minutes = _num(df, "minutes_s1")
        matches = _num(df, "matches_s1")
        denom = matches * 90 + 1e-6
        ratio = minutes / denom
        ratio = ratio.where((matches != 0) & matches.notna())
        out["minutes_availability_share_s1"] = ratio

    # offensive_duel_wins_per90_s1
    if _has_columns(df, ["Offensive duels per 90_s1", "Offensive duels won, %_s1"]):
        od = _num(df, "Offensive duels per 90_s1")
        odw = _num(df, "Offensive duels won, %_s1")
        out["offensive_duel_wins_per90_s1"] = od * (odw / 100.0)

    # defensive_duel_success_dispersion
    if any(f"Defensive duels won, %_s{k}" in df.columns for k in range(1, 6)):
        out["defensive_duel_success_dispersion"] = _compute_defensive_dispersion(df, index)

    # mv_season_growth_ratio_s1
    if _has_columns(df, ["mv_start_eur_s1", "mv_end_eur_s1"]):
        mv_start = _num(df, "mv_start_eur_s1")
        mv_end = _num(df, "mv_end_eur_s1")
        growth = mv_end / (mv_start + 1e-6) - 1.0
        growth = growth.where((mv_start != 0) & mv_start.notna() & mv_end.notna())
        out["mv_season_growth_ratio_s1"] = growth

    # fee_retention_ratio_s1
    if _has_columns(df, ["tm_prior_last_paid_fee_eur_s1", "tm_prior_max_fee_eur_s1"]):
        last_fee = _num(df, "tm_prior_last_paid_fee_eur_s1")
        max_fee = _num(df, "tm_prior_max_fee_eur_s1")
        out["fee_retention_ratio_s1"] = last_fee / (max_fee + 1e-6)

    # paid_move_share_s1
    if _has_columns(df, ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]):
        paid = _num(df, "tm_prior_paid_transfer_count_s1")
        moves = _num(df, "tm_prior_move_count_s1")
        out["paid_move_share_s1"] = paid / (moves + 1e-6)

    return out