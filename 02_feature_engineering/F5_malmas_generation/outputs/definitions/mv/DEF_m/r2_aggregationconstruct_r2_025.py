_BASE = {
    "def_duel_won": [f"Defensive duels won, %_s{k}" for k in range(1, 6)],
    "def_duel_p90": [f"Defensive duels per 90_s{k}" for k in range(1, 6)],
    "succ_def_p90": [f"Successful defensive actions per 90_s{k}" for k in range(1, 6)],
    "tier": [f"tier_s{k}" for k in range(1, 6)],
    "club_tier": [f"club_tier_s{k}" for k in range(1, 6)],
    "interc_p90": [f"Interceptions per 90_s{k}" for k in range(1, 6)],
    "inj_days": [f"inj_days_out_s{k}" for k in range(1, 6)],
    "minutes": [f"minutes_s{k}" for k in range(1, 6)],
    "mv_end": [f"mv_season_end_eur_s{k}" for k in range(1, 6)],
    "aer_p90": [f"Aerial duels per 90_s{k}" for k in range(1, 6)],
    "aer_won": [f"Aerial duels won, %_s{k}" for k in range(1, 6)],
}


def _read_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return None


def _block(df, cols):
    n = len(df)
    arr = np.full((n, len(cols)), np.nan, dtype=float)
    for j, c in enumerate(cols):
        vals = _read_numeric(df, c)
        if vals is not None:
            arr[:, j] = vals
    return arr


def _weighted_rate(weights, rates):
    valid = np.isfinite(weights) & np.isfinite(rates)
    w = np.where(valid, weights, 0.0)
    r = np.where(valid, rates, 0.0)
    num = (w * r).sum(axis=1)
    den = w.sum(axis=1)
    out = np.full(weights.shape[0], np.nan, dtype=float)
    ok = valid.any(axis=1) & (den != 0) & np.isfinite(den)
    out[ok] = num[ok] / den[ok]
    return out


def _slope_neg_k(values, valid):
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
    with np.errstate(divide="ignore", invalid="ignore"):
        slope = (n * sxy - sx * sy) / den
    ok = (n >= 2) & (den != 0) & np.isfinite(slope)
    out[ok] = slope[ok]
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
    won = _block(df, _BASE["def_duel_won"])
    p90 = _block(df, _BASE["def_duel_p90"])
    out["def_duel_volume_weighted_win_rate_mean"] = _weighted_rate(p90, won / 100.0)

    # 2. Trend slope of defensive duel win %
    out["def_duel_win_trend_slope"] = _slope_neg_k(won, np.isfinite(won))

    # 3. Tier-adjusted defensive output slope
    succ = _block(df, _BASE["succ_def_p90"])
    tier = _block(df, _BASE["tier"])
    adj = succ * (9.0 - tier) / 8.0
    out["tier_adjusted_def_output_slope"] = _slope_neg_k(adj, np.isfinite(adj))

    # 4. Interception share of successful defensive actions
    inter = _block(df, _BASE["interc_p90"])
    valid_ratio = np.isfinite(inter) & np.isfinite(succ) & (succ > 0)
    safe_succ = np.where(valid_ratio, succ, 1.0)
    ratio = np.where(valid_ratio, inter / safe_succ, np.nan)
    out["interception_to_defensive_action_share_mean"] = _safe_mean(ratio, valid_ratio)

    # 5. Injury exposure share
    inj = _block(df, _BASE["inj_days"])
    mins = _block(df, _BASE["minutes"])
    total = inj + mins
    valid_share = np.isfinite(inj) & np.isfinite(mins) & np.isfinite(total) & (total > 0)
    safe_total = np.where(valid_share, total, 1.0)
    share = np.where(valid_share, inj / safe_total, np.nan)
    out["injury_exposure_share_mean"] = _safe_mean(share, valid_share)

    # 6. Log drawdown of current valuation from observed positive peak
    mv = _block(df, _BASE["mv_end"])
    pos = np.isfinite(mv) & (mv > 0)
    peak = np.where(pos, mv, -np.inf).max(axis=1)
    s1 = mv[:, 0]
    s1_ok = pos[:, 0] & pos.any(axis=1) & np.isfinite(peak)
    drawdown = np.full(len(df), np.nan, dtype=float)
    safe_s1 = np.where(s1_ok, s1, 1.0)
    safe_peak = np.where(s1_ok, peak, 1.0)
    drawdown[s1_ok] = np.log(safe_s1[s1_ok] / safe_peak[s1_ok])
    out["mv_drawdown_from_observed_peak_log"] = drawdown

    # 7. Volume-weighted aerial duel win rate
    aer_p90 = _block(df, _BASE["aer_p90"])
    aer_won = _block(df, _BASE["aer_won"])
    out["aerial_duel_win_rate_volume_weighted_mean"] = _weighted_rate(
        aer_p90, aer_won / 100.0
    )

    # 8. Competitive standing (league tier and club tier)
    club = _block(df, _BASE["club_tier"])
    valid_stand = np.isfinite(tier) & np.isfinite(club)
    score = np.where(
        valid_stand,
        0.5 * (club - 1.0) / 3.0 + 0.5 * (tier - 1.0) / 7.0,
        np.nan,
    )
    out["competitive_standing_mean_observed"] = _safe_mean(score, valid_stand)

    return out