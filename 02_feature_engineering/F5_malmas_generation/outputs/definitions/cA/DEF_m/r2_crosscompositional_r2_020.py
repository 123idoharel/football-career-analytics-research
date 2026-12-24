def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_log_change(df, num_col, den_col):
    if _missing_columns(df, [num_col, den_col]):
        return _nan_series(df)
    num = _numeric_series(df, num_col)
    den = _numeric_series(df, den_col)
    valid = (num > 0) & (den > 0)
    result = pd.Series(np.nan, index=df.index, dtype=float)
    result[valid] = np.log(num[valid]) - np.log(den[valid])
    return result


def _safe_ratio(df, num_col, den_col, require_positive_den=True):
    if _missing_columns(df, [num_col, den_col]):
        return _nan_series(df)
    num = _numeric_series(df, num_col)
    den = _numeric_series(df, den_col)
    if require_positive_den:
        valid = num.notna() & den.notna() & (den > 0)
    else:
        valid = num.notna() & den.notna()
    result = pd.Series(np.nan, index=df.index, dtype=float)
    result[valid] = num[valid] / den[valid]
    return result


def _safe_product_pct(df, value_col, pct_col):
    if _missing_columns(df, [value_col, pct_col]):
        return _nan_series(df)
    value = _numeric_series(df, value_col)
    pct = _numeric_series(df, pct_col)
    return value * pct / 100.0


def _ball_winning_efficiency_mean(df):
    slot_effs = {}
    for k in range(1, 6):
        int_col = f"PAdj Interceptions_s{k}"
        duel_col = f"Defensive duels won, %_s{k}"
        if int_col in df.columns and duel_col in df.columns:
            ints = _numeric_series(df, int_col)
            duels = _numeric_series(df, duel_col)
            eff = ints * duels / 100.0
            eff[ints.isna() | duels.isna()] = np.nan
            slot_effs[k] = eff
    if not slot_effs:
        return _nan_series(df)
    eff_df = pd.DataFrame(slot_effs, index=df.index)
    return eff_df.mean(axis=1, skipna=True)


def _duel_win_turning_points(df):
    # Oldest to newest: s5 -> s1
    ordered_slots = [5, 4, 3, 2, 1]
    cols = [f"Defensive duels won, %_s{k}" for k in ordered_slots]
    present = [c for c in cols if c in df.columns]
    result = pd.Series(np.nan, index=df.index, dtype=float)
    if not present:
        return result
    matrix = pd.DataFrame(
        {c: _numeric_series(df, c) for c in cols if c in df.columns},
        index=df.index,
    )
    matrix = matrix[[c for c in cols if c in matrix.columns]]
    values = matrix.to_numpy(dtype=float)
    for i in range(values.shape[0]):
        row = values[i]
        obs = row[~np.isnan(row)]
        if obs.shape[0] < 3:
            continue
        diffs = np.diff(obs)
        signs = np.sign(diffs)
        nonzero = signs[signs != 0]
        if nonzero.shape[0] < 2:
            result.iloc[i] = 0.0
        else:
            result.iloc[i] = float(np.sum(nonzero[1:] != nonzero[:-1]))
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # Valuation features
    out["end_to_start_valuation_drift_log_s1"] = _safe_log_change(
        df, "mv_end_eur_s1", "mv_start_eur_s1"
    )
    out["mv_start_share_of_career_peak_s1"] = _safe_ratio(
        df, "mv_start_eur_s1", "tm_prior_max_fee_eur_s1", require_positive_den=True
    )

    # Defensive features
    out["ball_winning_efficiency_mean"] = _ball_winning_efficiency_mean(df)
    if _missing_columns(df, ["Defensive duels per 90_s1", "Defensive duels won, %_s1"]):
        out["defensive_duels_won_per_90_s1"] = _nan_series(df)
    else:
        duels_p90 = _numeric_series(df, "Defensive duels per 90_s1")
        duels_pct = _numeric_series(df, "Defensive duels won, %_s1")
        out["defensive_duels_won_per_90_s1"] = duels_p90 * duels_pct / 100.0

    # Passing features
    out["successful_progressive_passes_per_90_s1"] = _safe_product_pct(
        df, "Progressive passes per 90_s1", "Accurate progressive passes, %_s1"
    )
    out["forward_pass_share_s1"] = _safe_ratio(
        df, "Forward passes per 90_s1", "Passes per 90_s1", require_positive_den=True
    )

    # Temporal pattern feature
    out["duel_win_turning_points"] = _duel_win_turning_points(df)

    # Workload feature
    out["log_workload_step_s2_to_s1"] = _safe_log_change(
        df, "minutes_s1", "minutes_s2"
    )

    return out