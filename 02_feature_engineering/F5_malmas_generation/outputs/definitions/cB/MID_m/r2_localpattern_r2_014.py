def _slot_names(base, n=5):
    return [f"{base}_s{k}" for k in range(1, n + 1)]


def _slot_matrix(df, base, n=5):
    cols = _slot_names(base, n)
    data = {}
    for c in cols:
        if c in df.columns:
            data[c] = pd.to_numeric(df[c], errors="coerce")
        else:
            data[c] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(data, index=df.index, columns=cols)


def _pooled_p75(mat):
    vals = mat.to_numpy(dtype=float).ravel()
    vals = vals[~np.isnan(vals)]
    if vals.size == 0:
        return np.nan
    return float(np.quantile(vals, 0.75))


def _share_above_pooled_p75(mat):
    T = _pooled_p75(mat)
    observed = mat.notna()
    counts = observed.sum(axis=1).astype(float)
    if not np.isfinite(T):
        return pd.Series(np.nan, index=mat.index, dtype=float)
    above = (mat.gt(T) & observed).sum(axis=1).astype(float)
    shares = above / counts.replace(0, np.nan)
    return shares


def _product_slot_mean(mat_a, mat_b):
    prod = mat_a * mat_b / 100.0
    return prod.mean(axis=1, skipna=True)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    required = [
        "Key passes per 90", "xA per 90", "Touches in box per 90",
        "Long passes per 90", "Accurate long passes, %",
        "Progressive runs per 90", "Aerial duels per 90",
        "Aerial duels won, %", "Accurate passes to final third, %",
        "Passes to final third per 90", "Interceptions per 90",
    ]
    missing = [b for b in required
               if not all(c in df.columns for c in _slot_names(b))]
    # Missing base columns yield NaN-valued features instead of errors.

    kp = _slot_matrix(df, "Key passes per 90")
    out["key_pass_high_volume_share"] = _share_above_pooled_p75(kp)

    xa = _slot_matrix(df, "xA per 90")
    out["xA_high_quality_season_share"] = _share_above_pooled_p75(xa)

    tb = _slot_matrix(df, "Touches in box per 90")
    out["box_touch_high_volume_share"] = _share_above_pooled_p75(tb)

    lp = _slot_matrix(df, "Long passes per 90")
    lpa = _slot_matrix(df, "Accurate long passes, %")
    out["completed_long_pass_volume_observed_mean"] = _product_slot_mean(lp, lpa)

    pr = _slot_matrix(df, "Progressive runs per 90")
    out["progressive_run_high_volume_share"] = _share_above_pooled_p75(pr)

    ad = _slot_matrix(df, "Aerial duels per 90")
    adw = _slot_matrix(df, "Aerial duels won, %")
    out["aerial_duels_won_count_observed_mean"] = _product_slot_mean(ad, adw)

    ft = _slot_matrix(df, "Accurate passes to final third, %")
    observed_count = ft.notna().sum(axis=1)
    latest = ft.bfill(axis=1).iloc[:, 0]
    career_mean = ft.mean(axis=1, skipna=True)
    deviation = latest - career_mean
    out["final_third_accuracy_recency_deviation"] = deviation.where(observed_count >= 2)

    ic = _slot_matrix(df, "Interceptions per 90")
    out["interception_high_volume_share"] = _share_above_pooled_p75(ic)

    return out