def _safe_numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_matrix(df, base):
    """Return an (n_rows, 5) float array with columns s1..s5 (NaN where missing)."""
    cols = []
    for k in range(1, 6):
        cols.append(_safe_numeric_series(df, f"{base}_s{k}").to_numpy(dtype="float64"))
    return np.column_stack(cols)


def _observed_mean(mat):
    mask = ~np.isnan(mat)
    counts = mask.sum(axis=1)
    sums = np.where(mask, mat, 0.0).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        means = np.where(counts > 0, sums / np.maximum(counts, 1), np.nan)
    return means, counts


def _observed_slope(mat):
    """Least-squares slope vs t = -k (s1 = -1 ... s5 = -5), observed slots only."""
    t_values = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    slopes = np.full(mat.shape[0], np.nan, dtype="float64")
    for i in range(mat.shape[0]):
        row = mat[i]
        mask = ~np.isnan(row)
        if mask.sum() < 2:
            continue
        coeffs = np.polyfit(t_values[mask], row[mask], 1)
        slopes[i] = coeffs[0]
    return slopes


def _check_base_columns(df, base_columns):
    missing = [c for c in base_columns if c not in df.columns]
    return missing


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    required = [
        "Accurate vertical passes, %",
        "Accurate passes, %",
        "Crosses per 90",
        "Successful attacking actions per 90",
    ]
    _check_base_columns(df, required)  # Missing bases yield NaN outputs via helpers.

    # ---- Accurate vertical passes, % ----
    vp = _slot_matrix(df, "Accurate vertical passes, %")
    vp_mean, _ = _observed_mean(vp)
    out["vertical_pass_accuracy_mean_observed"] = vp_mean

    out["vertical_pass_accuracy_trend_slope"] = _observed_slope(vp)

    vp_s1 = vp[:, 0]
    vp_hist_mean, vp_hist_counts = _observed_mean(vp[:, 1:])
    s1_vs_hist = np.where(
        (~np.isnan(vp_s1)) & (vp_hist_counts > 0),
        vp_s1 - vp_hist_mean,
        np.nan,
    )
    out["vertical_pass_accuracy_s1_vs_history"] = s1_vs_hist

    club_tier_d = _safe_numeric_series(df, "club_tier_d").to_numpy(dtype="float64")
    out["vertical_pass_accuracy_x_club_tier_d"] = vp_s1 * club_tier_d

    # ---- Accurate passes, % ----
    ap = _slot_matrix(df, "Accurate passes, %")
    out["pass_accuracy_trend_slope"] = _observed_slope(ap)

    ap_s1 = ap[:, 0]
    tier_s1 = _safe_numeric_series(df, "tier_s1").to_numpy(dtype="float64")
    tier_d = _safe_numeric_series(df, "tier_d").to_numpy(dtype="float64")
    out["pass_accuracy_s1_x_tier_step"] = ap_s1 * (tier_s1 - tier_d)

    # ---- Crosses per 90 ----
    cr = _slot_matrix(df, "Crosses per 90")
    cr_mean, _ = _observed_mean(cr)
    with np.errstate(invalid="ignore"):
        out["log1p_crosses_per90_mean_observed"] = np.log1p(cr_mean)

    # ---- Successful attacking actions per 90 ----
    sa = _slot_matrix(df, "Successful attacking actions per 90")
    sa_slope = _observed_slope(sa)
    sa_mean, sa_counts = _observed_mean(sa)
    with np.errstate(invalid="ignore", divide="ignore"):
        normalised = np.where(
            (sa_counts >= 2) & (sa_mean != 0) & (~np.isnan(sa_slope)),
            sa_slope / sa_mean,
            np.nan,
        )
    out["successful_attacking_trend_slope_normalised"] = normalised

    return out