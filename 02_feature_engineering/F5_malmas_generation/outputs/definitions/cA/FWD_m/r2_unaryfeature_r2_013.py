def _slot_map(df, base):
    prefix = base + "_s"
    found = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                found[int(suffix)] = c
    return dict(sorted(found.items()))


def _slot_matrix(df, base):
    slots = _slot_map(df, base)
    ks = np.array(list(slots.keys()), dtype=float)
    if len(slots) == 0:
        return ks, np.empty((len(df), 0), dtype=float), False
    vals = np.column_stack([
        pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        for col in slots.values()
    ])
    return ks, vals, True


def _slope_recency(ks, vals):
    mask = ~np.isnan(vals)
    x = np.broadcast_to(-ks, vals.shape)
    y = np.where(mask, vals, 0.0)
    xm = np.where(mask, x, 0.0)
    n = mask.sum(axis=1).astype(float)
    sx = xm.sum(axis=1)
    sy = y.sum(axis=1)
    sxy = (xm * y).sum(axis=1)
    sxx = (xm * xm).sum(axis=1)
    denom = n * sxx - sx * sx
    with np.errstate(divide="ignore", invalid="ignore"):
        slope = (n * sxy - sx * sy) / denom
    valid = (n >= 2) & (denom != 0)
    return np.where(valid, slope, np.nan)


def _observed_mean(vals):
    mask = ~np.isnan(vals)
    n = mask.sum(axis=1).astype(float)
    s = np.where(mask, vals, 0.0).sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        mean = s / n
    return np.where(n >= 1, mean, np.nan)


def _observed_max(vals):
    mask = ~np.isnan(vals)
    n = mask.sum(axis=1)
    filled = np.where(mask, vals, -np.inf)
    mx = filled.max(axis=1) if vals.shape[1] > 0 else np.full(vals.shape[0], -np.inf)
    return np.where(n >= 1, mx, np.nan)


def _observed_cv(vals):
    mask = ~np.isnan(vals)
    n = mask.sum(axis=1).astype(float)
    y = np.where(mask, vals, 0.0)
    s = y.sum(axis=1)
    ss = (y * y).sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        mean = s / n
        var = (ss - s * s / n) / (n - 1)
        std = np.sqrt(np.maximum(var, 0.0))
        cv = std / mean
    valid = (n >= 2) & (mean != 0)
    return np.where(valid, cv, np.nan)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # Trend slopes (min_slots_required = 2)
    for base, name in [
        ("Successful attacking actions per 90", "successful_attacking_actions_per90_trend_slope"),
        ("Defensive duels won, %", "defensive_duels_won_pct_trend_slope"),
        ("Offensive duels won, %", "offensive_duels_won_pct_trend_slope"),
        ("Shots on target, %", "shots_on_target_pct_trend_slope"),
        ("Received passes per 90", "received_passes_per90_trend_slope"),
    ]:
        ks, vals, present = _slot_matrix(df, base)
        if present:
            out[name] = _slope_recency(ks, vals)
        else:
            out[name] = _nan_series(df)

    # Observed peak (min_slots_required = 1)
    ks, vals, present = _slot_matrix(df, "Key passes per 90")
    out["key_passes_per90_observed_peak"] = _observed_max(vals) if present else _nan_series(df).values

    # Observed means (min_slots_required = 1)
    for base, name in [
        ("Aerial duels won, %", "aerial_duels_won_pct_observed_mean"),
        ("Accurate passes to penalty area, %", "accurate_passes_to_penalty_area_pct_observed_mean"),
    ]:
        ks, vals, present = _slot_matrix(df, base)
        out[name] = _observed_mean(vals) if present else _nan_series(df).values

    # Coefficient of variation (min_slots_required = 2, null if mean is 0)
    ks, vals, present = _slot_matrix(df, "Progressive runs per 90")
    out["progressive_runs_per90_observed_cv"] = _observed_cv(vals) if present else _nan_series(df).values

    # Distance from prime age (min_slots_required = 1)
    if "age_s1" in df.columns:
        age = pd.to_numeric(df["age_s1"], errors="coerce")
        out["age_s1_distance_from_prime"] = (age - 27).abs()
    else:
        out["age_s1_distance_from_prime"] = _nan_series(df)

    return out