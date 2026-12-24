_SLOTS = 5


def _col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)


def _slot_matrix(df, template):
    cols = [template.format(k) for k in range(1, _SLOTS + 1)]
    arrays = [_col(df, c) for c in cols]
    if any(a is None for a in arrays):
        return None
    return np.column_stack(arrays)


def _safe_div(num, den):
    den = np.asarray(den, dtype=float)
    safe = np.where((den != 0) & ~np.isnan(den), den, np.nan)
    return np.asarray(num, dtype=float) / safe


def _ols_slope_negated(Y):
    mask = ~np.isnan(Y)
    k = np.arange(1, Y.shape[1] + 1, dtype=float)
    Yz = np.where(mask, Y, 0.0)
    cnt = mask.sum(axis=1).astype(float)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    mx = (mask * k).sum(axis=1) / safe_cnt
    my = Yz.sum(axis=1) / safe_cnt
    dx = np.where(mask, k - mx[:, None], 0.0)
    dy = np.where(mask, Yz - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)
    ok = (cnt >= 2) & (var > 0)
    slope = np.full(Y.shape[0], np.nan)
    slope[ok] = cov[ok] / var[ok]
    return -slope


def derive_features(df):
    n = len(df)
    idx = df.index
    out = {}

    def nan_col():
        return np.full(n, np.nan)

    # league_tier_step
    d = _col(df, "tier_d")
    s1 = _col(df, "tier_s1")
    out["league_tier_step"] = (d - s1) if (d is not None and s1 is not None) else nan_col()

    # progressive_passing_trend
    Y = _slot_matrix(df, "Progressive passes per 90_s{}")
    out["progressive_passing_trend"] = _ols_slope_negated(Y) if Y is not None else nan_col()

    # volume_weighted_dribble_success
    P = _slot_matrix(df, "Successful dribbles, %_s{}")
    D = _slot_matrix(df, "Dribbles per 90_s{}")
    if P is not None and D is not None:
        obs = ~np.isnan(P) & ~np.isnan(D)
        num = np.where(obs, (P / 100.0) * D, 0.0).sum(axis=1)
        den = np.where(obs, D, 0.0).sum(axis=1)
        out["volume_weighted_dribble_success"] = 100.0 * _safe_div(num, den)
    else:
        out["volume_weighted_dribble_success"] = nan_col()

    # final_third_entry_consistency (coefficient of variation)
    F = _slot_matrix(df, "Passes to final third per 90_s{}")
    if F is not None:
        mask = ~np.isnan(F)
        cnt = mask.sum(axis=1).astype(float)
        Fz = np.where(mask, F, 0.0)
        mean = _safe_div(Fz.sum(axis=1), cnt)
        mean_b = np.where(np.isnan(mean), 0.0, mean)
        dev = np.where(mask, F - mean_b[:, None], 0.0)
        var = _safe_div((dev * dev).sum(axis=1), cnt - 1.0)
        std = np.sqrt(var)
        cv = _safe_div(std, mean)
        cv = np.where((cnt >= 2) & (mean != 0), cv, np.nan)
        out["final_third_entry_consistency"] = cv
    else:
        out["final_third_entry_consistency"] = nan_col()

    # starter_share_index
    minutes = _col(df, "minutes_s1")
    matches = _col(df, "matches_s1")
    if minutes is not None and matches is not None:
        out["starter_share_index"] = _safe_div(minutes, matches * 90.0)
    else:
        out["starter_share_index"] = nan_col()

    # chance_quality_per_key_pass
    xa = _col(df, "xA per 90_s1")
    kp = _col(df, "Key passes per 90_s1")
    if xa is not None and kp is not None:
        out["chance_quality_per_key_pass"] = _safe_div(xa, kp)
    else:
        out["chance_quality_per_key_pass"] = nan_col()

    # valuation_to_career_peak_ratio
    mv = _col(df, "mv_pre_transfer_eur")
    peak = _col(df, "tm_prior_max_fee_eur_s1")
    if mv is not None and peak is not None:
        out["valuation_to_career_peak_ratio"] = _safe_div(mv, peak)
    else:
        out["valuation_to_career_peak_ratio"] = nan_col()

    # mean_injury_days_observed
    I = _slot_matrix(df, "inj_days_out_s{}")
    if I is not None:
        mask = ~np.isnan(I)
        cnt = mask.sum(axis=1).astype(float)
        total = np.where(mask, I, 0.0).sum(axis=1)
        out["mean_injury_days_observed"] = _safe_div(total, cnt)
    else:
        out["mean_injury_days_observed"] = nan_col()

    # defensive_duel_success_trend
    Dd = _slot_matrix(df, "Defensive duels won, %_s{}")
    out["defensive_duel_success_trend"] = _ols_slope_negated(Dd) if Dd is not None else nan_col()

    # carry_versus_pass_progression_share
    runs = _col(df, "Progressive runs per 90_s1")
    passes = _col(df, "Progressive passes per 90_s1")
    if runs is not None and passes is not None:
        out["carry_versus_pass_progression_share"] = _safe_div(runs, runs + passes)
    else:
        out["carry_versus_pass_progression_share"] = nan_col()

    return pd.DataFrame(out, index=idx)