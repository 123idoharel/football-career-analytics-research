def _get_column(df, col, n):
    if col not in df.columns:
        return np.full(n, np.nan, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _has_any(df, cols):
    return any(c in df.columns for c in cols)


def _slot_matrix(df, prefix, slots, n):
    cols = []
    for k in slots:
        cols.append(_get_column(df, f"{prefix}{k}", n))
    return np.column_stack(cols) if cols else np.empty((n, 0))


def _slot_mean(arr):
    n = arr.shape[0]
    if arr.shape[1] == 0:
        return np.full(n, np.nan)
    valid = np.isfinite(arr)
    cnt = valid.sum(axis=1)
    total = np.where(valid, arr, 0.0).sum(axis=1)
    return np.where(cnt > 0, total / np.maximum(cnt, 1), np.nan)


def _slot_std_ddof0(arr):
    n = arr.shape[0]
    if arr.shape[1] == 0:
        return np.full(n, np.nan)
    valid = np.isfinite(arr)
    cnt = valid.sum(axis=1)
    total = np.where(valid, arr, 0.0).sum(axis=1)
    mean = total / np.maximum(cnt, 1)
    dev = np.where(valid, arr - mean[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / np.maximum(cnt, 1)
    return np.where(cnt >= 2, np.sqrt(var), np.nan)


def _safe_ratio(num, den, ok):
    safe_den = np.where(ok, den, 1.0)
    safe_num = np.where(ok, num, 0.0)
    return np.where(ok, safe_num / safe_den, np.nan)


def _slot_ratio_mean(num_arr, den_arr, den_positive_only=True):
    ok = np.isfinite(num_arr) & np.isfinite(den_arr)
    if den_positive_only:
        ok = ok & (den_arr > 0)
    ratio = _safe_ratio(num_arr, den_arr, ok)
    return _slot_mean(np.where(ok, ratio, np.nan))


def _interception_growth(inter_arr, age_arr):
    n = inter_arr.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        valid_slots = [
            k for k in range(inter_arr.shape[1])
            if np.isfinite(inter_arr[i, k]) and np.isfinite(age_arr[i, k])
        ]
        if len(valid_slots) < 2:
            continue
        recent = valid_slots[0]   # s1 is the most recent season
        oldest = valid_slots[-1]
        age_diff = age_arr[i, recent] - age_arr[i, oldest]
        if age_diff == 0:
            continue
        out[i] = (inter_arr[i, recent] - inter_arr[i, oldest]) / age_diff
    return out


def derive_features(df):
    n = len(df)
    index = df.index
    out = {}
    slots5 = [1, 2, 3, 4, 5]

    # 1. move_valuation_uplift_tier_adjusted
    name = "move_valuation_uplift_tier_adjusted"
    base = ["mv_start_eur_s1", "mv_end_eur_s2", "tier_s1", "tier_s2"]
    if not _has_any(df, base):
        out[name] = np.full(n, np.nan)
    else:
        mv1 = _get_column(df, "mv_start_eur_s1", n)
        mv2 = _get_column(df, "mv_end_eur_s2", n)
        t1 = _get_column(df, "tier_s1", n)
        t2 = _get_column(df, "tier_s2", n)
        ok = (np.isfinite(mv1) & np.isfinite(mv2) & (mv1 > 0) & (mv2 > 0)
              & np.isfinite(t1) & np.isfinite(t2))
        a = np.where(ok, mv1, 1.0)
        b = np.where(ok, mv2, 1.0)
        val = np.log(a / b) * (t2 - t1)
        out[name] = np.where(ok, val, np.nan)

    # 2. defensive_output_league_strength_scaled
    name = "defensive_output_league_strength_scaled"
    base = ["Successful defensive actions per 90_s1", "tier_s1"]
    if not _has_any(df, base):
        out[name] = np.full(n, np.nan)
    else:
        d1 = _get_column(df, "Successful defensive actions per 90_s1", n)
        t1 = _get_column(df, "tier_s1", n)
        out[name] = d1 * t1

    # 3. interception_growth_per_year
    name = "interception_growth_per_year"
    inter = _slot_matrix(df, "Interceptions per 90_s", slots5, n)
    ages = _slot_matrix(df, "age_s", slots5, n)
    if not _has_any(df, [f"Interceptions per 90_s{k}" for k in slots5] + [f"age_s{k}" for k in slots5]):
        out[name] = np.full(n, np.nan)
    else:
        out[name] = _interception_growth(inter, ages)

    # 4. aerial_duels_won_per_90_mean
    name = "aerial_duels_won_per_90_mean"
    duels = _slot_matrix(df, "Aerial duels per 90_s", slots5, n)
    pct = _slot_matrix(df, "Aerial duels won, %_s", slots5, n)
    if not _has_any(df, [f"Aerial duels per 90_s{k}" for k in slots5] + [f"Aerial duels won, %_s{k}" for k in slots5]):
        out[name] = np.full(n, np.nan)
    else:
        ok = np.isfinite(duels) & np.isfinite(pct)
        prod = np.where(ok, duels * pct / 100.0, np.nan)
        out[name] = _slot_mean(prod)

    # 5. ground_duel_win_rate_consistency
    name = "ground_duel_win_rate_consistency"
    ground = _slot_matrix(df, "Defensive duels won, %_s", slots5, n)
    if not _has_any(df, [f"Defensive duels won, %_s{k}" for k in slots5]):
        out[name] = np.full(n, np.nan)
    else:
        out[name] = _slot_std_ddof0(ground)

    # 6. market_value_per_defensive_output
    name = "market_value_per_defensive_output"
    base = ["Successful defensive actions per 90_s1", "mv_end_eur_s1"]
    if not _has_any(df, base):
        out[name] = np.full(n, np.nan)
    else:
        mv = _get_column(df, "mv_end_eur_s1", n)
        d1 = _get_column(df, "Successful defensive actions per 90_s1", n)
        ok = np.isfinite(mv) & np.isfinite(d1) & (mv > 0) & (d1 > 0)
        a = np.where(ok, mv, 1.0)
        b = np.where(ok, d1, 1.0)
        out[name] = np.where(ok, np.log(a) - np.log(b), np.nan)

    # 7. fouls_per_successful_defensive_action
    name = "fouls_per_successful_defensive_action"
    fouls = _slot_matrix(df, "Fouls per 90_s", slots5, n)
    succ = _slot_matrix(df, "Successful defensive actions per 90_s", slots5, n)
    if not _has_any(df, [f"Fouls per 90_s{k}" for k in slots5] + [f"Successful defensive actions per 90_s{k}" for k in slots5]):
        out[name] = np.full(n, np.nan)
    else:
        out[name] = _slot_ratio_mean(fouls, succ, den_positive_only=True)

    # 8. progressive_pass_share_mean
    name = "progressive_pass_share_mean"
    prog = _slot_matrix(df, "Progressive passes per 90_s", slots5, n)
    passes = _slot_matrix(df, "Passes per 90_s", slots5, n)
    if not _has_any(df, [f"Progressive passes per 90_s{k}" for k in slots5] + [f"Passes per 90_s{k}" for k in slots5]):
        out[name] = np.full(n, np.nan)
    else:
        out[name] = _slot_ratio_mean(prog, passes, den_positive_only=True)

    # 9. injury_days_per_1000_minutes_recent
    name = "injury_days_per_1000_minutes_recent"
    slots3 = [1, 2, 3]
    inj = _slot_matrix(df, "inj_days_out_s", slots3, n)
    mins = _slot_matrix(df, "minutes_s", slots3, n)
    if not _has_any(df, [f"inj_days_out_s{k}" for k in slots3] + [f"minutes_s{k}" for k in slots3]):
        out[name] = np.full(n, np.nan)
    else:
        ok = np.isfinite(inj) & np.isfinite(mins) & (mins > 0)
        rate = np.where(ok, _safe_ratio(inj, mins, ok) * 1000.0, np.nan)
        out[name] = _slot_mean(rate)

    return pd.DataFrame(out, index=index)