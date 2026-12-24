SLOTS = [1, 2, 3, 4, 5]


def _col(df, name):
    """Return numeric column if present; otherwise an all-NaN series (missing base column)."""
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_matrix(df, prefix):
    """Matrix (n_rows x 5) of slot values for a given column prefix; NaN where missing."""
    data = {k: _col(df, f"{prefix}_s{k}").to_numpy() for k in SLOTS}
    return np.column_stack([data[k] for k in SLOTS]).astype("float64")


def _masked_slope(Y, x):
    """
    Row-wise least-squares slope of Y against x, using only non-NaN entries.
    Requires at least 2 observed entries and non-zero x variance; otherwise NaN.
    """
    Y = np.asarray(Y, dtype="float64")
    x = np.asarray(x, dtype="float64")
    M = ~np.isnan(Y)
    Yz = np.where(M, Y, 0.0)
    xb = np.broadcast_to(x, Y.shape)
    Xz = np.where(M, xb, 0.0)

    cnt = M.sum(axis=1)
    safe = np.where(cnt > 0, cnt, 1)
    mx = Xz.sum(axis=1) / safe
    my = Yz.sum(axis=1) / safe

    dx = np.where(M, xb - mx[:, None], 0.0)
    dy = np.where(M, Yz - my[:, None], 0.0)
    sxy = (dx * dy).sum(axis=1)
    sxx = (dx * dx).sum(axis=1)

    out = np.full(Y.shape[0], np.nan)
    ok = (cnt >= 2) & (sxx > 0)
    out[ok] = sxy[ok] / sxx[ok]
    return out


def _masked_mean(M_values):
    """Row-wise mean ignoring NaN; NaN if no valid entry."""
    M_values = np.asarray(M_values, dtype="float64")
    valid = ~np.isnan(M_values)
    cnt = valid.sum(axis=1)
    safe = np.where(cnt > 0, cnt, 1)
    total = np.where(valid, M_values, 0.0).sum(axis=1)
    out = np.full(M_values.shape[0], np.nan)
    ok = cnt > 0
    out[ok] = total[ok] / safe[ok]
    return out


def build_derived_features(df):
    index = df.index
    features = {}

    # 1. finishing_gap_trend_slope
    conceded = _slot_matrix(df, "Conceded goals per 90")
    xg_against = _slot_matrix(df, "xG against per 90")
    gap = conceded - xg_against  # NaN propagates where either is missing
    features["finishing_gap_trend_slope"] = _masked_slope(
        gap, np.array(SLOTS, dtype="float64")
    )

    # 2. shot_quality_faced_per_shot_mean
    shots_against = _slot_matrix(df, "Shots against per 90")
    shots_safe = np.where(shots_against > 0, shots_against, np.nan)
    q = xg_against / shots_safe  # NaN where shots <= 0 or missing
    features["shot_quality_faced_per_shot_mean"] = _masked_mean(q)

    # 3. workload_at_club_quality_s1
    # Note: club_tier_s1 is referenced by the logic but is not listed in base_columns.
    # If absent, the feature is returned as NaN.
    shots_s1 = _col(df, "Shots against per 90_s1")
    tier_s1 = _col(df, "club_tier_s1")
    tier_valid = tier_s1.where(tier_s1.isin([1, 2, 3, 4]))
    multiplier = (5 - tier_valid) / 4.0
    features["workload_at_club_quality_s1"] = (shots_s1 * multiplier).to_numpy()

    # 4. save_rate_coefficient_of_variation
    save_rate = _slot_matrix(df, "Save rate, %")
    valid = ~np.isnan(save_rate)
    cnt = valid.sum(axis=1)
    safe_cnt = np.where(cnt > 0, cnt, 1)
    sr_mean = np.where(valid, save_rate, 0.0).sum(axis=1) / safe_cnt
    sq_dev = np.where(valid, save_rate - sr_mean[:, None], 0.0) ** 2
    sr_std = np.sqrt(sq_dev.sum(axis=1) / safe_cnt)
    cv = np.full(save_rate.shape[0], np.nan)
    ok = (cnt >= 2) & (sr_mean != 0)
    cv[ok] = sr_std[ok] / np.abs(sr_mean[ok])
    features["save_rate_coefficient_of_variation"] = cv

    # 5. long_pass_share_trend_slope
    long_passes = _slot_matrix(df, "Long passes per 90")
    passes = _slot_matrix(df, "Passes per 90")
    passes_safe = np.where(passes > 0, passes, np.nan)
    share = long_passes / passes_safe  # NaN where passes <= 0 or missing
    features["long_pass_share_trend_slope"] = _masked_slope(
        share, np.array(SLOTS, dtype="float64")
    )

    # 6. successful_long_passes_per_90_mean
    accurate_pct = _slot_matrix(df, "Accurate long passes, %")
    successful = long_passes * accurate_pct / 100.0  # NaN propagates
    features["successful_long_passes_per_90_mean"] = _masked_mean(successful)

    # 7. minutes_growth_log_slope
    minutes = _slot_matrix(df, "minutes")
    minutes_valid = np.where(minutes >= 0, minutes, np.nan)
    log_minutes = np.full(minutes_valid.shape, np.nan)
    m_ok = ~np.isnan(minutes_valid)
    log_minutes[m_ok] = np.log1p(minutes_valid[m_ok])
    neg_slot_index = -np.array(SLOTS, dtype="float64")  # more recent seasons -> larger x
    features["minutes_growth_log_slope"] = _masked_slope(log_minutes, neg_slot_index)

    # 8. valuation_per_shot_stopping_s1
    # Output per the explicit definition: ln(mv_start_eur_s1) - ln(Save rate, %_s1 / 100),
    # each term guarded to be defined only when strictly positive.
    mv_s1 = _col(df, "mv_start_eur_s1")
    save_s1 = _col(df, "Save rate, %_s1")
    mv_pos = mv_s1.where(mv_s1 > 0)
    save_pos = save_s1.where(save_s1 > 0)
    ln_mv = np.log(mv_pos)
    ln_save = np.log(save_pos / 100.0)
    features["valuation_per_shot_stopping_s1"] = (ln_mv - ln_save).to_numpy()

    result = pd.DataFrame(features, index=index)
    return result[list(features.keys())]