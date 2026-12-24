def _column_values(df, col, n):
    if col not in df.columns:
        return np.full(n, np.nan, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _slot_matrix(df, base_name, slots=(1, 2, 3, 4, 5)):
    n = len(df)
    cols = [_column_values(df, f"{base_name}_s{k}", n) for k in slots]
    return np.column_stack(cols)


def _safe_divide(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    out = np.full(num.shape, np.nan, dtype=float)
    ok = (~np.isnan(num)) & (~np.isnan(den)) & (den != 0)
    out[ok] = num[ok] / den[ok]
    return out


def _observed_stats(mat):
    mask = ~np.isnan(mat)
    counts = mask.sum(axis=1)
    sums = np.where(mask, mat, 0.0).sum(axis=1)
    means = np.full(mat.shape[0], np.nan, dtype=float)
    ok = counts > 0
    means[ok] = sums[ok] / counts[ok]
    return mask, counts, means


def _observed_mean_row(mat):
    _, _, means = _observed_stats(mat)
    return means


def _cv_observed(mat, min_slots=2):
    mask, counts, means = _observed_stats(mat)
    mean_f = np.where(np.isnan(means), 0.0, means)
    sq_dev = np.where(mask, (np.where(mask, mat, 0.0) - mean_f[:, None]) ** 2, 0.0)
    safe_counts = np.where(counts > 0, counts, 1)
    std = np.sqrt(sq_dev.sum(axis=1) / safe_counts)
    ok = (counts >= min_slots) & (~np.isnan(means)) & (means != 0)
    out = np.full(mat.shape[0], np.nan, dtype=float)
    out[ok] = std[ok] / means[ok]
    return out


def _slope_observed(mat, t_values, min_slots=2):
    # Closed-form least-squares slope, equivalent to numpy.polyfit degree 1
    mask = ~np.isnan(mat)
    t = np.asarray(t_values, dtype=float)[None, :] * np.ones_like(mat)
    y0 = np.where(mask, mat, 0.0)
    t0 = np.where(mask, t, 0.0)
    cnt = mask.sum(axis=1).astype(float)
    sx = t0.sum(axis=1)
    sy = y0.sum(axis=1)
    sxy = (t0 * y0).sum(axis=1)
    sxx = (t0 * t0).sum(axis=1)
    denom = cnt * sxx - sx ** 2
    ok = (cnt >= min_slots) & (denom != 0)
    out = np.full(mat.shape[0], np.nan, dtype=float)
    out[ok] = (cnt[ok] * sxy[ok] - sx[ok] * sy[ok]) / denom[ok]
    return out


def compute_derived_features(df):
    n = len(df)
    index = df.index
    result = {}

    # 1. Coefficient of variation of defensive duels won % over observed slots
    duel_won_mat = _slot_matrix(df, "Defensive duels won, %")
    result["def_duel_win_cv_observed"] = _cv_observed(duel_won_mat, min_slots=2)

    # 2. Completed progressive passes per 90 (s1)
    prog_p90 = _column_values(df, "Progressive passes per 90_s1", n)
    prog_acc = _column_values(df, "Accurate progressive passes, %_s1", n)
    completed = np.full(n, np.nan, dtype=float)
    ok = (~np.isnan(prog_p90)) & (~np.isnan(prog_acc))
    completed[ok] = prog_p90[ok] * prog_acc[ok] / 100.0
    result["completed_progressive_passes_per90_s1"] = completed

    # 3. Aerial share of defensive work (s1)
    aerial = _column_values(df, "Aerial duels per 90_s1", n)
    def_p90 = _column_values(df, "Defensive duels per 90_s1", n)
    result["aerial_share_of_defensive_work_s1"] = _safe_divide(
        aerial, aerial + def_p90
    )

    # 4. Mean successful defensive actions per 90 over observed slots
    succ_mat = _slot_matrix(df, "Successful defensive actions per 90")
    result["succ_def_actions_mean_observed"] = _observed_mean_row(succ_mat)

    # 5. Recent defensive load relative to observed baseline
    def_mat = _slot_matrix(df, "Defensive duels per 90")
    s1_def = def_mat[:, 0]
    baseline = _observed_mean_row(def_mat)
    load_ratio = np.full(n, np.nan, dtype=float)
    ok = (~np.isnan(s1_def)) & (~np.isnan(baseline)) & (baseline != 0)
    load_ratio[ok] = s1_def[ok] / baseline[ok]
    result["recent_defensive_load_vs_baseline"] = load_ratio

    # 6. Shot block share of successful defensive actions (s1)
    shots_blocked = _column_values(df, "Shots blocked per 90_s1", n)
    succ_s1 = _column_values(df, "Successful defensive actions per 90_s1", n)
    result["shot_block_share_of_def_actions_s1"] = _safe_divide(shots_blocked, succ_s1)

    # 7. Long pass share (s1)
    long_p = _column_values(df, "Long passes per 90_s1", n)
    passes = _column_values(df, "Passes per 90_s1", n)
    result["long_pass_share_s1"] = _safe_divide(long_p, passes)

    # 8. Mean yellow card rate over observed slots
    yellow_mat = _slot_matrix(df, "Yellow cards per 90")
    result["yellow_card_rate_mean_observed"] = _observed_mean_row(yellow_mat)

    # 9. Trend slope of average pass length over time (s1 -> -1, s5 -> -5)
    pass_len_mat = _slot_matrix(df, "Average pass length, m")
    t_values = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    result["pass_length_trend_slope_observed"] = _slope_observed(
        pass_len_mat, t_values, min_slots=2
    )

    return pd.DataFrame(result, index=index)