_SLOT_COUNT = 5


def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _ols_slope_recency(y_matrix):
    t = -np.arange(1, _SLOT_COUNT + 1, dtype=float)
    mask = ~np.isnan(y_matrix)
    y0 = np.where(mask, y_matrix, 0.0)
    n = mask.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)
    mean_t = (mask * t).sum(axis=1) / n_safe
    mean_y = y0.sum(axis=1) / n_safe
    dt = np.where(mask, t - mean_t[:, None], 0.0)
    dy = np.where(mask, y0 - mean_y[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    var_safe = np.where(var > 0, var, 1.0)
    slope = cov / var_safe
    valid = (n >= 2) & (var > 0)
    return np.where(valid, slope, np.nan)


def _slot_matrix(df, base_name):
    cols = [f"{base_name}_s{k}" for k in range(1, _SLOT_COUNT + 1)]
    return np.column_stack([_get_numeric(df, c).to_numpy() for c in cols])


def _safe_ratio(numer, denom):
    denom = denom.where(denom != 0)
    return numer / denom


def _build_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Key passes per 90 trend slope
    kp = _slot_matrix(df, "Key passes per 90")
    out["key_passes_per90_trend_slope"] = _ols_slope_recency(kp)

    # 2. Completed smart passes per 90 (s1)
    smart = _get_numeric(df, "Smart passes per 90_s1")
    smart_acc = _get_numeric(df, "Accurate smart passes, %_s1")
    out["completed_smart_passes_per90_s1"] = smart * smart_acc / 100.0

    # 3. Interceptions per 90 trend slope
    ic = _slot_matrix(df, "Interceptions per 90")
    out["interceptions_per90_trend_slope"] = _ols_slope_recency(ic)

    # 4. Assist overperformance history mean
    diffs = []
    for k in range(1, _SLOT_COUNT + 1):
        a = _get_numeric(df, f"Assists per 90_s{k}")
        x = _get_numeric(df, f"xA per 90_s{k}")
        diffs.append((a - x).where(a.notna() & x.notna()))
    diff_df = pd.concat(diffs, axis=1)
    out["assist_overperformance_history_mean"] = diff_df.mean(axis=1, skipna=True)

    # 5. Forward pass share (s1)
    fwd = _get_numeric(df, "Forward passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    out["forward_pass_share_s1"] = _safe_ratio(fwd, passes)

    # 6. Progressive carry success (s1)
    prog = _get_numeric(df, "Progressive runs per 90_s1")
    drib = _get_numeric(df, "Successful dribbles, %_s1")
    out["progressive_carry_success_s1"] = prog * drib / 100.0

    # 7. Pass length dispersion
    pl = _slot_matrix(df, "Average pass length, m")
    pl_df = pd.DataFrame(pl, index=df.index)
    out["pass_length_dispersion_observed"] = pl_df.std(axis=1, ddof=1)

    # 8. Passing ambition vs security gap (s1)
    final_third = _get_numeric(df, "Accurate passes to final third, %_s1")
    short_med = _get_numeric(df, "Accurate short / medium passes, %_s1")
    out["passing_ambition_security_gap_s1"] = final_third - short_med

    # 9. Defensive action yield (s1)
    def_actions = _get_numeric(df, "Successful defensive actions per 90_s1")
    def_duels = _get_numeric(df, "Defensive duels per 90_s1")
    out["defensive_action_yield_s1"] = _safe_ratio(def_actions, def_duels)

    # 10. Club tier step (s1 minus d)
    tier_s1 = _get_numeric(df, "club_tier_s1")
    tier_d = _get_numeric(df, "club_tier_d")
    out["club_tier_step_s1"] = tier_s1 - tier_d

    return out


def derive_features(df):
    feature_order = [
        "key_passes_per90_trend_slope",
        "completed_smart_passes_per90_s1",
        "interceptions_per90_trend_slope",
        "assist_overperformance_history_mean",
        "forward_pass_share_s1",
        "progressive_carry_success_s1",
        "pass_length_dispersion_observed",
        "passing_ambition_security_gap_s1",
        "defensive_action_yield_s1",
        "club_tier_step_s1",
    ]
    result = _build_features(df)
    return result[feature_order].astype(float)