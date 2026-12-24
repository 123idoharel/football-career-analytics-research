def _numeric_column(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator, require_positive_denominator=True):
    if require_positive_denominator:
        valid_denominator = denominator.where(denominator > 0)
    else:
        valid_denominator = denominator.where(denominator != 0)
    return numerator / valid_denominator


def _slot_matrix(df, prefix, slots):
    columns = [f"{prefix}_s{k}" if prefix.endswith(",") is False else f"{prefix}s{k}" for k in slots]
    matrix = np.full((len(df), len(slots)), np.nan)
    for j, column in enumerate(columns):
        if column in df.columns:
            matrix[:, j] = pd.to_numeric(df[column], errors="coerce").to_numpy(dtype="float64")
    return matrix


def _pass_length_drift_slope(df):
    slots = [1, 2, 3, 4, 5]
    columns = [f"Average pass length, m_s{k}" for k in slots]
    matrix = np.full((len(df), len(slots)), np.nan)
    for j, column in enumerate(columns):
        if column in df.columns:
            matrix[:, j] = pd.to_numeric(df[column], errors="coerce").to_numpy(dtype="float64")

    mask = ~np.isnan(matrix)
    values = np.where(mask, matrix, 0.0)
    t = -np.array(slots, dtype="float64")

    count = mask.sum(axis=1).astype("float64")
    valid_count = count >= 2
    safe_count = np.where(valid_count, count, 1.0)

    t_mean = (mask * t).sum(axis=1) / safe_count
    y_mean = values.sum(axis=1) / safe_count

    t_centered = np.where(mask, t[None, :] - t_mean[:, None], 0.0)
    y_centered = np.where(mask, values - y_mean[:, None], 0.0)

    numerator = (t_centered * y_centered).sum(axis=1)
    denominator = (t_centered ** 2).sum(axis=1)

    valid = valid_count & (denominator > 0)
    safe_denominator = np.where(valid, denominator, 1.0)
    slope = np.where(valid, numerator / safe_denominator, np.nan)
    return pd.Series(slope, index=df.index, dtype="float64")


def _interception_volatility(df):
    slots = [1, 2, 3, 4, 5]
    columns = [f"Interceptions per 90_s{k}" for k in slots]
    matrix = np.full((len(df), len(slots)), np.nan)
    for j, column in enumerate(columns):
        if column in df.columns:
            matrix[:, j] = pd.to_numeric(df[column], errors="coerce").to_numpy(dtype="float64")

    mask = ~np.isnan(matrix)
    values = np.where(mask, matrix, 0.0)
    count = mask.sum(axis=1).astype("float64")
    valid_count = count >= 2
    safe_count = np.where(valid_count, count, 1.0)

    mean = values.sum(axis=1) / safe_count
    squared_dev = np.where(mask, (values - mean[:, None]) ** 2, 0.0).sum(axis=1)
    variance = squared_dev / np.where(valid_count, count - 1.0, 1.0)
    std = np.sqrt(np.where(valid_count, variance, np.nan))
    return pd.Series(std, index=df.index, dtype="float64")


def _box_touches_recent_vs_prior_gap(df):
    s1 = _numeric_column(df, "Touches in box per 90_s1")

    older_slots = [2, 3, 4, 5]
    columns = [f"Touches in box per 90_s{k}" for k in older_slots]
    matrix = np.full((len(df), len(older_slots)), np.nan)
    for j, column in enumerate(columns):
        if column in df.columns:
            matrix[:, j] = pd.to_numeric(df[column], errors="coerce").to_numpy(dtype="float64")

    mask = ~np.isnan(matrix)
    values = np.where(mask, matrix, 0.0)
    count = mask.sum(axis=1).astype("float64")
    valid_count = count >= 1
    safe_count = np.where(valid_count, count, 1.0)
    older_mean = values.sum(axis=1) / safe_count
    older_mean = np.where(valid_count, older_mean, np.nan)

    older_mean_series = pd.Series(older_mean, index=df.index, dtype="float64")
    return s1 - older_mean_series


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    # 1. Forward pass directness share (s1)
    fwd_s1 = _numeric_column(df, "Forward passes per 90_s1")
    passes_s1 = _numeric_column(df, "Passes per 90_s1")
    result["forward_pass_directness_share_s1"] = _safe_ratio(fwd_s1, passes_s1)

    # 2. xA per key pass quality (s1)
    xa_s1 = _numeric_column(df, "xA per 90_s1")
    key_passes_s1 = _numeric_column(df, "Key passes per 90_s1")
    result["xa_per_key_pass_quality_s1"] = _safe_ratio(xa_s1, key_passes_s1)

    # 3. Completed forward passes per 90 (s1)
    fwd_pct_s1 = _numeric_column(df, "Accurate forward passes, %_s1")
    result["completed_forward_passes_per90_s1"] = fwd_s1 * fwd_pct_s1 / 100.0

    # 4. Pass length drift slope (OLS over observed slots, t = -k)
    result["pass_length_drift_slope"] = _pass_length_drift_slope(df)

    # 5. Box arrival per penalty area pass (s1)
    touches_box_s1 = _numeric_column(df, "Touches in box per 90_s1")
    pen_area_passes_s1 = _numeric_column(df, "Passes to penalty area per 90_s1")
    result["box_arrival_per_penalty_area_pass_s1"] = _safe_ratio(touches_box_s1, pen_area_passes_s1)

    # 6. Aerial share of total duels (s1)
    aerial_s1 = _numeric_column(df, "Aerial duels per 90_s1")
    duels_s1 = _numeric_column(df, "Duels per 90_s1")
    result["aerial_share_of_total_duels_s1"] = _safe_ratio(aerial_s1, duels_s1)

    # 7. Interception volatility (sample std over observed slots)
    result["interception_volatility"] = _interception_volatility(df)

    # 8. Box touches recent vs prior gap
    result["box_touches_recent_vs_prior_gap"] = _box_touches_recent_vs_prior_gap(df)

    # 9. Expected output per log market value (s1 only)
    xg_s1 = _numeric_column(df, "xG per 90_s1")
    mv = _numeric_column(df, "mv_pre_transfer_eur")
    expected_output = xg_s1 + xa_s1
    mv_positive = mv.where(mv > 0)
    log_mv = np.log(mv_positive)
    log_mv = log_mv.where(log_mv != 0)
    result["expected_output_per_log_market_value"] = expected_output / log_mv

    return result