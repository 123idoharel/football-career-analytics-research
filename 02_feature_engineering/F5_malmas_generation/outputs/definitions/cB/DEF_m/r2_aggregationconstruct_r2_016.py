SLOTS = (1, 2, 3, 4, 5)


def _resolve(df, base, k):
    """Return the numeric array for base column at slot k, or None if absent."""
    candidates = [f"{base}_s{k}"]
    if k == 1:
        candidates.append(base)
    for name in candidates:
        if name in df.columns:
            return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return None


def _get_single(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)


def _nan_out(n):
    return np.full(n, np.nan, dtype=float)


def _pooled_pct(df, acc_base, vol_base):
    """Volume-weighted pooled percentage over observed slots.
    Returns (values, number_of_valid_slots_per_row)."""
    n = len(df)
    num = np.zeros(n, dtype=float)
    den = np.zeros(n, dtype=float)
    cnt = np.zeros(n, dtype=int)
    for k in SLOTS:
        acc = _resolve(df, acc_base, k)
        vol = _resolve(df, vol_base, k)
        if acc is None or vol is None:
            continue
        valid = ~np.isnan(acc) & ~np.isnan(vol)
        num[valid] += acc[valid] / 100.0 * vol[valid]
        den[valid] += vol[valid]
        cnt[valid] += 1
    value = _nan_out(n)
    ok = (cnt > 0) & (den > 0)
    value[ok] = 100.0 * num[ok] / den[ok]
    return value, cnt


def _feat_mv_end_to_prior_peak_fee_ratio_s1(df):
    n = len(df)
    out = _nan_out(n)
    mv = _get_single(df, "mv_end_eur_s1")
    peak = _get_single(df, "tm_prior_max_fee_eur_s1")
    if mv is None or peak is None:
        return out
    ok = ~np.isnan(mv) & (mv > 0) & ~np.isnan(peak) & (peak > 0)
    out[ok] = mv[ok] / peak[ok]
    return out


def _feat_defensive_actions_tier_weighted_mean(df):
    n = len(df)
    out = _nan_out(n)
    num = np.zeros(n, dtype=float)
    den = np.zeros(n, dtype=float)
    for k in SLOTS:
        act = _resolve(df, "Successful defensive actions per 90", k)
        tier = _resolve(df, "tier", k)
        if act is None or tier is None:
            continue
        valid = ~np.isnan(act) & ~np.isnan(tier)
        w = 9.0 - tier[valid]
        num[valid] += w * act[valid]
        den[valid] += w
    ok = den > 0
    out[ok] = num[ok] / den[ok]
    return out


def _feat_pass_completion_volume_weighted_career(df):
    value, _ = _pooled_pct(df, "Accurate passes, %", "Passes per 90")
    return value


def _feat_interception_share_s1(df):
    n = len(df)
    out = _nan_out(n)
    inter = _resolve(df, "Interceptions per 90", 1)
    duels = _resolve(df, "Defensive duels per 90", 1)
    if inter is None or duels is None:
        return out
    ok = ~np.isnan(inter) & ~np.isnan(duels) & (duels != 0)
    out[ok] = inter[ok] / duels[ok]
    return out


def _feat_penalty_area_pass_success_volume_weighted(df):
    value, _ = _pooled_pct(
        df, "Accurate passes to penalty area, %", "Passes to penalty area per 90"
    )
    return value


def _feat_minutes_per_match_trend_slope(df):
    n = len(df)
    out = _nan_out(n)
    cnt = np.zeros(n, dtype=float)
    Sx = np.zeros(n, dtype=float)
    Sy = np.zeros(n, dtype=float)
    Sxy = np.zeros(n, dtype=float)
    Sxx = np.zeros(n, dtype=float)
    for k in SLOTS:
        mins = _resolve(df, "minutes", k)
        mats = _resolve(df, "matches", k)
        if mins is None or mats is None:
            continue
        valid = ~np.isnan(mins) & ~np.isnan(mats) & (mats > 0)
        y = np.zeros(n, dtype=float)
        y[valid] = mins[valid] / mats[valid]
        x = -float(k)
        v = valid.astype(float)
        cnt += v
        Sx += v * x
        Sy += v * y
        Sxy += v * x * y
        Sxx += v * x * x
    denom = cnt * Sxx - Sx ** 2
    ok = (cnt >= 2) & (denom != 0)
    out[ok] = (cnt * Sxy - Sx * Sy)[ok] / denom[ok]
    return out


def _feat_yellow_cards_per_foul_latest(df):
    n = len(df)
    out = _nan_out(n)
    yc = _resolve(df, "Yellow cards per 90", 1)
    fouls = _resolve(df, "Fouls per 90", 1)
    if yc is None or fouls is None:
        return out
    ok = ~np.isnan(yc) & ~np.isnan(fouls) & (fouls != 0)
    out[ok] = yc[ok] / fouls[ok]
    return out


def _feat_duel_win_volume_weighted_latest_vs_career(df):
    n = len(df)
    out = _nan_out(n)
    latest = _resolve(df, "Duels won, %", 1)
    if latest is None:
        return out
    career, cnt = _pooled_pct(df, "Duels won, %", "Duels per 90")
    ok = ~np.isnan(latest) & ~np.isnan(career) & (cnt >= 2)
    out[ok] = latest[ok] - career[ok]
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["mv_end_to_prior_peak_fee_ratio_s1"] = _feat_mv_end_to_prior_peak_fee_ratio_s1(df)
    out["defensive_actions_tier_weighted_mean"] = _feat_defensive_actions_tier_weighted_mean(df)
    out["pass_completion_volume_weighted_career"] = _feat_pass_completion_volume_weighted_career(df)
    out["interception_share_of_defensive_engagements_s1"] = _feat_interception_share_s1(df)
    out["penalty_area_pass_success_volume_weighted"] = _feat_penalty_area_pass_success_volume_weighted(df)
    out["minutes_per_match_trend_slope"] = _feat_minutes_per_match_trend_slope(df)
    out["yellow_cards_per_foul_latest"] = _feat_yellow_cards_per_foul_latest(df)
    out["duel_win_volume_weighted_latest_vs_career"] = _feat_duel_win_volume_weighted_latest_vs_career(df)
    return out