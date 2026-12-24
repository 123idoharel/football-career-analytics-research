SEASON_SLOTS = [1, 2, 3, 4, 5]


def _get_numeric(df, col):
    """Return a numeric Series aligned to df.index. Missing columns yield all-NaN."""
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _pooled_weighted_mean(df, value_prefix, weight_prefix, scale=1.0):
    """
    Exposure-weighted mean over jointly observed slots:
    sum_k(value_k * weight_k) / sum_k(weight_k), optionally divided by scale.
    Null where no slot is jointly observed or the weight sum is <= 0.
    """
    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    count = pd.Series(0, index=df.index)

    for k in SEASON_SLOTS:
        v = _get_numeric(df, f"{value_prefix}_s{k}")
        w = _get_numeric(df, f"{weight_prefix}_s{k}")
        mask = v.notna() & w.notna()
        num = num + (v * w).where(mask, 0.0)
        den = den + w.where(mask, 0.0)
        count = count + mask.astype(int)

    result = pd.Series(np.nan, index=df.index, dtype=float)
    valid = (count > 0) & (den > 0)
    result[valid] = (num[valid] / den[valid]) / scale
    return result


def _pooled_ratio(df, numer_prefix, denom_prefix):
    """
    Pooled ratio sum(numerator) / sum(denominator) over jointly observed slots.
    Null where no slot is jointly observed or the denominator sum is <= 0.
    """
    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    count = pd.Series(0, index=df.index)

    for k in SEASON_SLOTS:
        n = _get_numeric(df, f"{numer_prefix}_s{k}")
        d = _get_numeric(df, f"{denom_prefix}_s{k}")
        mask = n.notna() & d.notna()
        num = num + n.where(mask, 0.0)
        den = den + d.where(mask, 0.0)
        count = count + mask.astype(int)

    result = pd.Series(np.nan, index=df.index, dtype=float)
    valid = (count > 0) & (den > 0)
    result[valid] = num[valid] / den[valid]
    return result


def _safe_ratio_positive_denom(numer, denom):
    """Ratio numer / denom, null where numer or denom is null or denom <= 0."""
    result = pd.Series(np.nan, index=numer.index, dtype=float)
    valid = numer.notna() & denom.notna() & (denom > 0)
    result[valid] = numer[valid] / denom[valid]
    return result


def _log_change(start, end):
    """log(end) - log(start), only where both values are strictly positive."""
    result = pd.Series(np.nan, index=start.index, dtype=float)
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    result[valid] = [
        math.log(e) - math.log(s)
        for s, e in zip(start[valid].tolist(), end[valid].tolist())
    ]
    return result


def derive_gk_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Exposure-weighted pooled prevented goals per 90 (weight = minutes)
    out["gk_minutes_weighted_prevented_goals_obs"] = _pooled_weighted_mean(
        df,
        value_prefix="Prevented goals per 90",
        weight_prefix="minutes",
    )

    # 2. Pooled exits per 90 / shots against per 90
    out["gk_exits_per_shot_faced_pooled_obs"] = _pooled_ratio(
        df,
        numer_prefix="Exits per 90",
        denom_prefix="Shots against per 90",
    )

    # 3. Long pass accuracy, weighted by long passes per 90, divided by 100
    out["gk_long_pass_accuracy_volume_weighted_obs"] = _pooled_weighted_mean(
        df,
        value_prefix="Accurate long passes, %",
        weight_prefix="Long passes per 90",
        scale=100.0,
    )

    # 4. Vertical pass accuracy, weighted by vertical passes per 90, divided by 100
    out["gk_vertical_pass_accuracy_volume_weighted_obs"] = _pooled_weighted_mean(
        df,
        value_prefix="Accurate vertical passes, %",
        weight_prefix="Vertical passes per 90",
        scale=100.0,
    )

    # 5. Clean sheet rate weighted by matches
    out["gk_clean_sheet_rate_matches_weighted_obs"] = _pooled_weighted_mean(
        df,
        value_prefix="clean_sheet_rate",
        weight_prefix="matches",
    )

    # 6. Injury spell concentration in most recent season
    inj_max = _get_numeric(df, "inj_max_days_s1")
    inj_out = _get_numeric(df, "inj_days_out_s1")
    out["gk_injury_spell_concentration_s1"] = _safe_ratio_positive_denom(inj_max, inj_out)

    # 7. Log change in market value within most recent season
    mv_start = _get_numeric(df, "mv_start_eur_s1")
    mv_end = _get_numeric(df, "mv_end_eur_s1")
    out["gk_market_value_in_season_log_change_s1"] = _log_change(mv_start, mv_end)

    return out