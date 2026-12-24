def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _slot_matrix(df, pattern):
    cols = [pattern.format(k) for k in range(1, 6)]
    return np.column_stack([_numeric_series(df, c).to_numpy() for c in cols])


def _safe_divide(num, den):
    den = np.asarray(den, dtype=float)
    ok = den != 0
    den_safe = np.where(ok, den, 1.0)
    return np.where(ok, np.asarray(num, dtype=float) / den_safe, np.nan)


def _nan_column(n):
    return np.full(n, np.nan, dtype=float)


def _passing_trend_slope(Y):
    x = -np.arange(1, 6, dtype=float)
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    cnt = M.sum(axis=1).astype(float)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)
    xbar = (M * x).sum(axis=1) / cnt_safe
    ybar = Y0.sum(axis=1) / cnt_safe
    dx = np.where(M, x - xbar[:, None], 0.0)
    dy = np.where(M, Y0 - ybar[:, None], 0.0)
    cov = (dx * dy).sum(axis=1) / cnt_safe
    var = (dx * dx).sum(axis=1) / cnt_safe
    valid = (cnt >= 2) & (var > 0)
    slope = cov / np.where(var > 0, var, 1.0)
    return np.where(valid, slope, np.nan)


def _mean_observed(Y):
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1).astype(float)
    total = np.where(M, Y, 0.0).sum(axis=1)
    mean = _safe_divide(total, cnt)
    return mean, cnt


def build_derived_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    # 1. final_third_passing_trend_slope
    base = [f"Passes to final third per 90_s{k}" for k in range(1, 6)]
    if _columns_present(df, base):
        Y = _slot_matrix(df, "Passes to final third per 90_s{}")
        out["final_third_passing_trend_slope"] = _passing_trend_slope(Y)
    else:
        out["final_third_passing_trend_slope"] = _nan_column(n)

    # 2. defensive_duel_form_deviation
    base = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    if _columns_present(df, base):
        Y = _slot_matrix(df, "Defensive duels won, %_s{}")
        mean, cnt = _mean_observed(Y)
        s1 = Y[:, 0]
        valid = (~np.isnan(s1)) & (cnt >= 2)
        out["defensive_duel_form_deviation"] = np.where(valid, s1 - mean, np.nan)
    else:
        out["defensive_duel_form_deviation"] = _nan_column(n)

    # 3. league_tier_step
    base = ["tier_d", "tier_s1"]
    if _columns_present(df, base):
        out["league_tier_step"] = (
            _numeric_series(df, "tier_s1") - _numeric_series(df, "tier_d")
        ).to_numpy()
    else:
        out["league_tier_step"] = _nan_column(n)

    # 4. club_standing_step
    base = ["club_tier_d", "club_tier_s1"]
    if _columns_present(df, base):
        out["club_standing_step"] = (
            _numeric_series(df, "club_tier_s1") - _numeric_series(df, "club_tier_d")
        ).to_numpy()
    else:
        out["club_standing_step"] = _nan_column(n)

    # 5. valuation_momentum_log_ratio
    base = ["mv_pre_transfer_eur", "mv_season_start_eur_s1"]
    if _columns_present(df, base):
        a = _numeric_series(df, "mv_pre_transfer_eur").to_numpy()
        b = _numeric_series(df, "mv_season_start_eur_s1").to_numpy()
        mask = (a > 0) & (b > 0)
        ratio = _safe_divide(a, np.where(mask, b, np.nan))
        ratio_safe = np.where(mask, ratio, 1.0)
        out["valuation_momentum_log_ratio"] = np.where(mask, np.log(ratio_safe), np.nan)
    else:
        out["valuation_momentum_log_ratio"] = _nan_column(n)

    # 6. recent_minutes_share
    base = [f"minutes_s{k}" for k in range(1, 6)]
    if _columns_present(df, base):
        Y = _slot_matrix(df, "minutes_s{}")
        total = np.where(~np.isnan(Y), Y, 0.0).sum(axis=1)
        s1 = Y[:, 0]
        share = _safe_divide(s1, np.where(total > 0, total, np.nan))
        out["recent_minutes_share"] = np.where(np.isnan(s1), np.nan, share)
    else:
        out["recent_minutes_share"] = _nan_column(n)

    # 7. creation_conversion_overperformance
    base = ["Assists per 90_s1", "xA per 90_s1"]
    if _columns_present(df, base):
        out["creation_conversion_overperformance"] = (
            _numeric_series(df, "Assists per 90_s1") - _numeric_series(df, "xA per 90_s1")
        ).to_numpy()
    else:
        out["creation_conversion_overperformance"] = _nan_column(n)

    # 8. successful_dribbles_per_90
    base = ["Dribbles per 90_s1", "Successful dribbles, %_s1"]
    if _columns_present(df, base):
        out["successful_dribbles_per_90"] = (
            _numeric_series(df, "Dribbles per 90_s1")
            * _numeric_series(df, "Successful dribbles, %_s1")
            / 100.0
        ).to_numpy()
    else:
        out["successful_dribbles_per_90"] = _nan_column(n)

    # 9. pass_accuracy_consistency_cv
    base = [f"Accurate passes, %_s{k}" for k in range(1, 6)]
    if _columns_present(df, base):
        Y = _slot_matrix(df, "Accurate passes, %_s{}")
        mean, cnt = _mean_observed(Y)
        M = ~np.isnan(Y)
        Y0 = np.where(M, Y, 0.0)
        cnt_safe = np.where(cnt > 0, cnt, 1.0)
        dev = np.where(M, Y - mean[:, None], 0.0)
        var = (dev * dev).sum(axis=1) / cnt_safe
        std = np.sqrt(var)
        cv = _safe_divide(std, mean)
        out["pass_accuracy_consistency_cv"] = np.where(cnt >= 2, cv, np.nan)
    else:
        out["pass_accuracy_consistency_cv"] = _nan_column(n)

    # 10. injury_days_mean_observed
    base = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if _columns_present(df, base):
        Y = _slot_matrix(df, "inj_days_out_s{}")
        mean, cnt = _mean_observed(Y)
        out["injury_days_mean_observed"] = np.where(cnt >= 1, mean, np.nan)
    else:
        out["injury_days_mean_observed"] = _nan_column(n)

    return out