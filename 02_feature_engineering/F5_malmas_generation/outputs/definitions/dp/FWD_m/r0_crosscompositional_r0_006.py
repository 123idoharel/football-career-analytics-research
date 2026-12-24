def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _stack_slots(df, prefix, n_slots=5):
    cols = []
    for k in range(1, n_slots + 1):
        cols.append(_get_numeric(df, f"{prefix}_s{k}").rename(k))
    return pd.concat(cols, axis=1)


def _safe_divide(numer, denom):
    denom = denom.where(denom > 0)
    return numer / denom


def _xg_slope_per_row(xg_matrix):
    slopes = np.full(xg_matrix.shape[0], np.nan, dtype=float)
    for i in range(xg_matrix.shape[0]):
        row = xg_matrix[i]
        mask = ~np.isnan(row)
        if mask.sum() < 2:
            continue
        k_idx = np.arange(1, row.shape[0] + 1)
        t = 6 - k_idx[mask]
        y = row[mask]
        coef = np.polyfit(t, y, 1)
        slopes[i] = coef[0]
    return slopes


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. finishing_overperformance_mean
    goals = _stack_slots(df, "Goals per 90")
    xg = _stack_slots(df, "xG per 90")
    diff = goals - xg
    out["finishing_overperformance_mean"] = diff.mean(axis=1, skipna=True)

    # 2. xg_per_90_trend_slope
    xg_matrix = xg.to_numpy(dtype=float)
    out["xg_per_90_trend_slope"] = _xg_slope_per_row(xg_matrix)

    # 3. market_value_to_peak_fee_ratio
    mv = _get_numeric(df, "mv_pre_transfer_eur")
    fee = _get_numeric(df, "tm_prior_max_fee_eur_s1")
    denom_fee = fee.clip(lower=1)
    ratio = mv / denom_fee
    ratio = ratio.where(mv.notna() & fee.notna() & (denom_fee != 0))
    out["market_value_to_peak_fee_ratio"] = ratio

    # 4. tier_adjusted_creation_output
    xg_s1 = _get_numeric(df, "xG per 90_s1")
    xa_s1 = _get_numeric(df, "xA per 90_s1")
    tier_s1 = _get_numeric(df, "tier_s1")
    tier_d = _get_numeric(df, "tier_d")
    tier_ratio = _safe_divide(tier_s1, tier_d)
    out["tier_adjusted_creation_output"] = (xg_s1 + xa_s1) * tier_ratio

    # 5. shot_quality_career_ratio
    shots = _stack_slots(df, "Shots per 90")
    x_mean = xg.mean(axis=1, skipna=True)
    y_mean = shots.mean(axis=1, skipna=True)
    out["shot_quality_career_ratio"] = _safe_divide(x_mean, y_mean)

    # 6. minutes_per_appearance_pooled
    minutes = _stack_slots(df, "minutes")
    matches = _stack_slots(df, "matches")
    sum_min = minutes.sum(axis=1, min_count=1)
    sum_matches = matches.sum(axis=1, min_count=1)
    out["minutes_per_appearance_pooled"] = _safe_divide(sum_min, sum_matches)

    # 7. injury_days_per_1000_minutes
    inj = _stack_slots(df, "inj_days_out")
    sum_inj = inj.sum(axis=1, min_count=1)
    minutes_k = sum_min / 1000.0
    out["injury_days_per_1000_minutes"] = _safe_divide(sum_inj, minutes_k)

    # 8. non_penalty_goal_volatility_cv
    npg = _stack_slots(df, "Non-penalty goals per 90")
    npg_mean = npg.mean(axis=1, skipna=True)
    npg_std = npg.std(axis=1, ddof=1, skipna=True)
    out["non_penalty_goal_volatility_cv"] = _safe_divide(npg_std, npg_mean)

    # 9. aerial_wins_per_90_recent
    aerial_per90 = _get_numeric(df, "Aerial duels per 90_s1")
    aerial_pct = _get_numeric(df, "Aerial duels won, %_s1")
    out["aerial_wins_per_90_recent"] = aerial_per90 * (aerial_pct / 100.0)

    return out