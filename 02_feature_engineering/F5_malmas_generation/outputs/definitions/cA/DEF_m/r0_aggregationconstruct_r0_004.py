def _slot_matrix(df, base, n_slots=5):
    """Return an (n_rows, n_slots) float array for base_s1..base_s5.
    Missing columns yield all-NaN slots instead of raising errors."""
    arr = np.full((len(df), n_slots), np.nan, dtype=float)
    for k in range(1, n_slots + 1):
        col = f"{base}_s{k}"
        if col in df.columns:
            arr[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return arr


def _column_or_nan(df, base):
    """Return a numeric Series for a single column, or an all-NaN Series if absent."""
    if base in df.columns:
        return pd.to_numeric(df[base], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _masked_mean(vals, mask):
    """Mean over slots where mask is True; NaN where no slot is observed."""
    total = np.where(mask, vals, 0.0).sum(axis=1)
    count = mask.sum(axis=1)
    count_safe = np.where(count > 0, count, 1)
    return np.where(count > 0, total / count_safe, np.nan)


def _product_mean(df, base_a, base_b, divisor=100.0):
    """Mean over slots of (a_k * b_k / divisor), where both are non-null."""
    A = _slot_matrix(df, base_a)
    B = _slot_matrix(df, base_b)
    mask = (~np.isnan(A)) & (~np.isnan(B))
    prod = np.where(mask, A * B / divisor, 0.0)
    total = prod.sum(axis=1)
    count = mask.sum(axis=1)
    count_safe = np.where(count > 0, count, 1)
    return np.where(count > 0, total / count_safe, np.nan)


def _slope_feature(df, base, min_slots=2):
    """OLS slope of value on t = -k (k=1 most recent), per row, over observed slots."""
    arr = _slot_matrix(df, base)
    M = ~np.isnan(arr)
    V = np.where(M, arr, 0.0)
    T = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    nn = M.sum(axis=1)
    nn_safe = np.where(nn > 0, nn, 1)
    mt = (M * T).sum(axis=1) / nn_safe
    mv = V.sum(axis=1) / nn_safe
    dt = T[None, :] - mt[:, None]
    dv = V - mv[:, None]
    cov = (M * dt * dv).sum(axis=1)
    var = (M * dt * dt).sum(axis=1)
    var_safe = np.where(var > 0, var, 1.0)
    valid = (nn >= min_slots) & (var > 0)
    return np.where(valid, cov / var_safe, np.nan)


def _cv_feature(df, base, min_slots=2):
    """Coefficient of variation (sample std, ddof=1) / mean over observed slots."""
    arr = _slot_matrix(df, base)
    M = ~np.isnan(arr)
    V = np.where(M, arr, 0.0)
    nn = M.sum(axis=1)
    nn_safe = np.where(nn > 0, nn, 1)
    mean = V.sum(axis=1) / nn_safe
    dev = np.where(M, arr - mean[:, None], 0.0)
    denom = np.where(nn - 1 > 0, nn - 1, 1)
    std = np.sqrt((dev ** 2).sum(axis=1) / denom)
    mean_safe = np.where(mean > 0, mean, 1.0)
    valid = (nn >= min_slots) & (mean > 0)
    return np.where(valid, std / mean_safe, np.nan)


def _minutes_per_appearance_mean(df):
    mins = _slot_matrix(df, "minutes")
    apps = _slot_matrix(df, "matches")
    mask = (~np.isnan(mins)) & (~np.isnan(apps)) & (apps > 0)
    apps_safe = np.where(mask, apps, 1.0)
    ratio = np.where(mask, mins / apps_safe, 0.0)
    total = ratio.sum(axis=1)
    count = mask.sum(axis=1)
    count_safe = np.where(count > 0, count, 1)
    return np.where(count > 0, total / count_safe, np.nan)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Defensive duel win trend slope
    out["def_duel_win_trend_slope"] = _slope_feature(
        df, "Defensive duels won, %", min_slots=2
    )

    # 2. Aerial duels won per 90 (volume-weighted), mean over observed seasons
    out["aerial_duels_won_per90_mean"] = _product_mean(
        df, "Aerial duels per 90", "Aerial duels won, %"
    )

    # 3. Successful progressive passes per 90, mean over observed seasons
    out["successful_progressive_passes_per90_mean"] = _product_mean(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )

    # 4. Won defensive duels per 90, mean over observed seasons
    out["won_defensive_duels_per90_mean"] = _product_mean(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    # 5. Minutes workload coefficient of variation
    out["minutes_workload_cv"] = _cv_feature(df, "minutes", min_slots=2)

    # 6. League tier change s1 vs s2 (negative = moved to stronger league)
    tier1 = _column_or_nan(df, "tier_s1")
    tier2 = _column_or_nan(df, "tier_s2")
    out["league_tier_change_s1_vs_s2"] = (tier1 - tier2).where(
        tier1.notna() & tier2.notna()
    )

    # 7. Mean club tier over observed seasons
    club_arr = _slot_matrix(df, "club_tier")
    club_mask = ~np.isnan(club_arr)
    out["club_tier_mean_observed"] = _masked_mean(club_arr, club_mask)

    # 8. Log market value growth between s1 and s2 starts
    mv1 = _column_or_nan(df, "mv_start_eur_s1")
    mv2 = _column_or_nan(df, "mv_start_eur_s2")
    valid_mv = mv1.notna() & mv2.notna() & (mv1 > 0) & (mv2 > 0)
    safe1 = mv1.where(valid_mv, 1.0).to_numpy(dtype=float)
    safe2 = mv2.where(valid_mv, 1.0).to_numpy(dtype=float)
    growth = np.log(safe1) - np.log(safe2)
    out["log_market_value_growth_s1_vs_s2"] = np.where(
        valid_mv.to_numpy(), growth, np.nan
    )

    # 9. Minutes per appearance, mean over observed seasons
    out["minutes_per_appearance_mean"] = _minutes_per_appearance_mean(df)

    # 10. Injury days out, mean over observed seasons
    inj_arr = _slot_matrix(df, "inj_days_out")
    inj_mask = ~np.isnan(inj_arr)
    out["injury_days_out_mean"] = _masked_mean(inj_arr, inj_mask)

    return out