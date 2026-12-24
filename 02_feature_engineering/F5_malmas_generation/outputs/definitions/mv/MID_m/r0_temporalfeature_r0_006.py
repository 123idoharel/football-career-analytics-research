def _numeric_block(df, cols):
    n = len(df)
    arrays = []
    for c in cols:
        if c in df.columns:
            arrays.append(pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float))
        else:
            arrays.append(np.full(n, np.nan))
    if not arrays:
        return np.empty((n, 0))
    return np.column_stack(arrays)


def _numeric_col(df, col):
    n = len(df)
    if col not in df.columns:
        return np.full(n, np.nan)
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _log_diff(a, b):
    base_valid = np.isfinite(a) & np.isfinite(b)
    a_s = np.where(base_valid, a, 1.0)
    b_s = np.where(base_valid, b, 1.0)
    valid = base_valid & (a_s > 0) & (b_s > 0)
    out = np.full(a.shape, np.nan)
    out[valid] = np.log(a_s[valid]) - np.log(b_s[valid])
    return out


def _slot_ols_slope(Y, t):
    n = Y.shape[0]
    mask = np.isfinite(Y)
    Yz = np.where(mask, Y, 0.0)
    cnt = mask.sum(axis=1)
    cnt_safe = np.maximum(cnt, 1)
    mt = (mask * t).sum(axis=1) / cnt_safe
    my = Yz.sum(axis=1) / cnt_safe
    dt = np.where(mask, t - mt[:, None], 0.0)
    dy = np.where(mask, Yz - my[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    valid = (cnt >= 2) & (var > 0)
    out = np.full(n, np.nan)
    out[valid] = cov[valid] / var[valid]
    return out


def _slot_cv(Y):
    n = Y.shape[0]
    mask = np.isfinite(Y)
    Yz = np.where(mask, Y, 0.0)
    cnt = mask.sum(axis=1)
    cnt_safe = np.maximum(cnt, 1)
    mean = Yz.sum(axis=1) / cnt_safe
    sq = np.where(mask, (Yz - mean[:, None]) ** 2, 0.0)
    std = np.sqrt(sq.sum(axis=1) / cnt_safe)
    valid = (cnt >= 2) & (mean != 0)
    out = np.full(n, np.nan)
    out[valid] = std[valid] / mean[valid]
    return out


def _tier_net_move(Y):
    n, m = Y.shape
    mask = np.isfinite(Y)
    cnt = mask.sum(axis=1)
    idx = np.arange(m)
    rows = np.arange(n)
    # Column index 0 is s1 (most recent); larger index = older season.
    oldest_idx = np.where(mask, idx, -1).max(axis=1)
    recent_idx = np.where(mask, idx, m).min(axis=1)
    oldest_idx = np.clip(oldest_idx, 0, m - 1)
    recent_idx = np.clip(recent_idx, 0, m - 1)
    out = Y[rows, oldest_idx] - Y[rows, recent_idx]
    out = np.where(cnt >= 2, out, np.nan)
    return out


def _injury_per_match(inj, mat):
    pair = np.isfinite(inj) & np.isfinite(mat)
    inj_sum = np.where(pair, inj, 0.0).sum(axis=1)
    mat_sum = np.where(pair, mat, 0.0).sum(axis=1)
    n_pairs = pair.sum(axis=1)
    valid = (n_pairs > 0) & (mat_sum != 0)
    out = np.full(inj.shape[0], np.nan)
    out[valid] = inj_sum[valid] / mat_sum[valid]
    return out


def _minutes_ratio(Y):
    mask = np.isfinite(Y)
    Yz = np.where(mask, Y, 0.0)
    cnt = mask.sum(axis=1)
    cnt_safe = np.maximum(cnt, 1)
    mean = Yz.sum(axis=1) / cnt_safe
    s1 = Y[:, 0]
    valid = np.isfinite(s1) & (cnt >= 1) & (mean != 0)
    out = np.full(Y.shape[0], np.nan)
    out[valid] = s1[valid] / mean[valid]
    return out


def derive_features(df):
    n = len(df)
    out = {}

    # 1. Log momentum between s1 and s2 market value
    if {"mv_season_end_eur_s1", "mv_season_end_eur_s2"}.issubset(df.columns):
        out["mv_log_momentum_s1_s2"] = _log_diff(
            _numeric_col(df, "mv_season_end_eur_s1"),
            _numeric_col(df, "mv_season_end_eur_s2"),
        )
    else:
        out["mv_log_momentum_s1_s2"] = np.full(n, np.nan)

    # 2. Net tier move over observed career window
    tier_cols = [f"tier_s{k}" for k in range(1, 6)]
    if any(c in df.columns for c in tier_cols):
        out["tier_net_move_over_observed"] = _tier_net_move(_numeric_block(df, tier_cols))
    else:
        out["tier_net_move_over_observed"] = np.full(n, np.nan)

    # 3. xA per 90 OLS trend slope (t = -k)
    xa_cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    if any(c in df.columns for c in xa_cols):
        t = -np.arange(1, 6, dtype=float)
        out["xA_per90_trend_slope"] = _slot_ols_slope(_numeric_block(df, xa_cols), t)
    else:
        out["xA_per90_trend_slope"] = np.full(n, np.nan)

    # 4. Progressive passes volatility (coefficient of variation)
    pp_cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    if any(c in df.columns for c in pp_cols):
        out["progressive_passes_volatility"] = _slot_cv(_numeric_block(df, pp_cols))
    else:
        out["progressive_passes_volatility"] = np.full(n, np.nan)

    # 5. Log gap between career peak fee and season-start valuation
    if {"tm_prior_max_fee_eur_s1", "mv_season_start_eur_s1"}.issubset(df.columns):
        out["log_career_peak_fee_gap_s1"] = _log_diff(
            _numeric_col(df, "tm_prior_max_fee_eur_s1"),
            _numeric_col(df, "mv_season_start_eur_s1"),
        )
    else:
        out["log_career_peak_fee_gap_s1"] = np.full(n, np.nan)

    # 6. Injury days per match over observed window
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    mat_cols = [f"matches_s{k}" for k in range(1, 6)]
    if any(c in df.columns for c in inj_cols) and any(c in df.columns for c in mat_cols):
        out["injury_days_per_match_observed"] = _injury_per_match(
            _numeric_block(df, inj_cols), _numeric_block(df, mat_cols)
        )
    else:
        out["injury_days_per_match_observed"] = np.full(n, np.nan)

    # 7. Recent minutes relative to observed mean
    min_cols = [f"minutes_s{k}" for k in range(1, 6)]
    if "minutes_s1" in df.columns:
        out["minutes_trend_recent_vs_observed_mean"] = _minutes_ratio(
            _numeric_block(df, min_cols)
        )
    else:
        out["minutes_trend_recent_vs_observed_mean"] = np.full(n, np.nan)

    # 8. Club tier move from s1 to s2 (s2 - s1)
    if {"club_tier_s1", "club_tier_s2"}.issubset(df.columns):
        out["club_tier_move_s2_to_s1"] = (
            _numeric_col(df, "club_tier_s2") - _numeric_col(df, "club_tier_s1")
        )
    else:
        out["club_tier_move_s2_to_s1"] = np.full(n, np.nan)

    # 9. Defensive duel win rate OLS trend (t = -k)
    dd_cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    if any(c in df.columns for c in dd_cols):
        t = -np.arange(1, 6, dtype=float)
        out["defensive_duel_win_rate_trend"] = _slot_ols_slope(_numeric_block(df, dd_cols), t)
    else:
        out["defensive_duel_win_rate_trend"] = np.full(n, np.nan)

    return pd.DataFrame(out, index=df.index)