def _get_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _stack(df, stem):
    return np.column_stack(
        [_get_col(df, f"{stem}_s{k}").to_numpy(dtype=float) for k in range(1, 6)]
    )


def _finite(arr):
    return np.isfinite(arr)


def _weighted_rate(weights, rates):
    valid = _finite(weights) & _finite(rates)
    w = np.where(valid, weights, 0.0)
    r = np.where(valid, rates, 0.0)
    num = np.sum(w * r, axis=1)
    den = np.sum(w, axis=1)
    any_valid = valid.any(axis=1)
    out = np.full(weights.shape[0], np.nan, dtype=float)
    ok = any_valid & (den != 0) & _finite(den)
    out[ok] = num[ok] / den[ok]
    return out


def _row_slope(values, valid):
    # x = -k for k = 1..5, so x = [-1, -2, -3, -4, -5]
    x = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    m = valid.astype(float)
    y = np.where(valid, values, 0.0)
    n = m.sum(axis=1)
    sx = (m * x).sum(axis=1)
    sy = y.sum(axis=1)
    sxx = (m * x * x).sum(axis=1)
    sxy = (y * x).sum(axis=1)
    den = n * sxx - sx ** 2
    out = np.full(values.shape[0], np.nan, dtype=float)
    ok = (n >= 2) & (den != 0)
    slope = np.full(values.shape[0], np.nan, dtype=float)
    slope[ok] = (n[ok] * sxy[ok] - sx[ok] * sy[ok]) / den[ok]
    out_ok = ok & _finite(slope)
    out[out_ok] = slope[out_ok]
    return out


def _safe_mean(values, valid):
    cnt = valid.sum(axis=1)
    s = np.where(valid, values, 0.0).sum(axis=1)
    out = np.full(values.shape[0], np.nan, dtype=float)
    ok = cnt > 0
    out[ok] = s[ok] / cnt[ok]
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Exposure-weighted defensive duel win rate
    won = _stack(df, "Defensive duels won, %")
    per90_duels = _stack(df, "Defensive duels per 90")
    out["def_duel_volume_weighted_win_rate_mean"] = _weighted_rate(
        per90_duels, won / 100.0
    )

    # 2. Trend slope of defensive duel win %
    won_valid = _finite(won)
    out["def_duel_win_trend_slope"] = _row_slope(won, won_valid)

    # 3. Tier-adjusted defensive output slope
    succ = _stack(df, "Successful defensive actions per 90")
    tier = _stack(df, "tier")
    adj = succ * (9.0 - tier) / 8.0
    out["tier_adjusted_def_output_slope"] = _row_slope(adj, _finite(adj))

    # 4. Interception share of successful defensive actions
    inter = _stack(df, "Interceptions per 90")
    valid_ratio = _finite(inter) & _finite(succ) & (succ > 0)
    safe_succ = np.where(valid_ratio, succ, 1.0)
    ratio = np.where(valid_ratio, inter / safe_succ, np.nan)
    out["interception_to_defensive_action_share_mean"] = _safe_mean(ratio, valid_ratio)

    # 5. Injury exposure share
    inj = _stack(df, "inj_days_out")
    mins = _stack(df, "minutes")
    total = inj + mins
    valid_share = _finite(inj) & _finite(mins) & _finite(total) & (total > 0)
    safe_total = np.where(valid_share, total, 1.0)
    share = np.where(valid_share, inj / safe_total, np.nan)
    out["injury_exposure_share_mean"] = _safe_mean(share, valid_share)

    # 6. Log drawdown of current valuation from observed positive peak
    mv = _stack(df, "mv_season_end_eur")
    pos = _finite(mv) & (mv > 0)
    peak = np.where(pos, mv, -np.inf).max(axis=1)
    s1 = mv[:, 0]
    s1_ok = pos[:, 0] & pos.any(axis=1) & _finite(peak)
    drawdown = np.full(df.shape[0], np.nan, dtype=float)
    safe_s1 = np.where(s1_ok, s1, 1.0)
    safe_peak = np.where(s1_ok, peak, 1.0)
    drawdown[s1_ok] = np.log(safe_s1[s1_ok] / safe_peak[s1_ok])
    out["mv_drawdown_from_observed_peak_log"] = drawdown

    # 7. Volume-weighted aerial duel win rate
    aer_per90 = _stack(df, "Aerial duels per 90")
    aer_won = _stack(df, "Aerial duels won, %")
    out["aerial_duel_win_rate_volume_weighted_mean"] = _weighted_rate(
        aer_per90, aer_won / 100.0
    )

    # 8. Competitive standing (league tier and club tier)
    club = _stack(df, "club_tier")
    valid_stand = _finite(tier) & _finite(club)
    score = np.where(
        valid_stand,
        0.5 * (club - 1.0) / 3.0 + 0.5 * (tier - 1.0) / 7.0,
        np.nan,
    )
    out["competitive_standing_mean_observed"] = _safe_mean(score, valid_stand)

    return out