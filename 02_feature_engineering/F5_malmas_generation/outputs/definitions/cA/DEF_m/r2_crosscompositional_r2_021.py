def _col_or_nan(df, name):
    if name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _log_change(num, den):
    valid = (num > 0) & (den > 0)
    out = pd.Series(np.nan, index=num.index, dtype=float)
    out[valid] = np.log(num[valid]) - np.log(den[valid])
    return out


def _ratio(num, den):
    valid = num.notna() & den.notna() & (den > 0)
    out = pd.Series(np.nan, index=num.index, dtype=float)
    out[valid] = num[valid] / den[valid]
    return out


def _ball_winning_mean(df):
    parts = []
    for k in range(1, 6):
        ints = _col_or_nan(df, f"PAdj Interceptions_s{k}")
        duels = _col_or_nan(df, f"Defensive duels won, %_s{k}")
        parts.append(ints * duels / 100.0)
    if not parts:
        return pd.Series(np.nan, index=df.index, dtype=float)
    stacked = pd.concat(parts, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _duel_turning_points(df):
    cols = [f"Defensive duels won, %_s{k}" for k in (5, 4, 3, 2, 1)]
    mat = np.column_stack([_col_or_nan(df, c).to_numpy() for c in cols])
    out = np.full(mat.shape[0], np.nan)
    for i in range(mat.shape[0]):
        obs = mat[i][~np.isnan(mat[i])]
        if obs.shape[0] < 3:
            continue
        signs = np.sign(np.diff(obs))
        signs = signs[signs != 0]
        if signs.shape[0] < 2:
            out[i] = 0.0
        else:
            out[i] = float(np.sum(signs[1:] != signs[:-1]))
    return pd.Series(out, index=df.index, dtype=float)


def derive_features(df):
    mv_start = _col_or_nan(df, "mv_start_eur_s1")
    mv_end = _col_or_nan(df, "mv_end_eur_s1")
    peak = _col_or_nan(df, "tm_prior_max_fee_eur_s1")

    duels_p90 = _col_or_nan(df, "Defensive duels per 90_s1")
    duels_pct = _col_or_nan(df, "Defensive duels won, %_s1")

    prog_p90 = _col_or_nan(df, "Progressive passes per 90_s1")
    prog_pct = _col_or_nan(df, "Accurate progressive passes, %_s1")
    pass_p90 = _col_or_nan(df, "Passes per 90_s1")
    fwd_p90 = _col_or_nan(df, "Forward passes per 90_s1")

    min_s1 = _col_or_nan(df, "minutes_s1")
    min_s2 = _col_or_nan(df, "minutes_s2")

    features = {
        "end_to_start_valuation_drift_log_s1": _log_change(mv_end, mv_start),
        "mv_start_share_of_career_peak_s1": _ratio(mv_start, peak),
        "ball_winning_efficiency_mean": _ball_winning_mean(df),
        "defensive_duels_won_per_90_s1": duels_p90 * duels_pct / 100.0,
        "successful_progressive_passes_per_90_s1": prog_p90 * prog_pct / 100.0,
        "forward_pass_share_s1": _ratio(fwd_p90, pass_p90),
        "duel_win_turning_points": _duel_turning_points(df),
        "log_workload_step_s2_to_s1": _log_change(min_s1, min_s2),
    }

    return pd.DataFrame(features, index=df.index)