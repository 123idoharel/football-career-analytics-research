def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _check_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    return missing


def _slot_matrix(df, prefix, k_range=range(1, 6), suffix_fmt="{}_s{}"):
    cols = []
    xs = []
    for k in k_range:
        name = suffix_fmt.format(prefix, k)
        if name in df.columns:
            cols.append(pd.to_numeric(df[name], errors="coerce").values)
            xs.append(-k)
    if not cols:
        return None, None
    mat = np.column_stack(cols).astype(float)
    return mat, np.array(xs, dtype=float)


def _row_slope(values_row, xs):
    mask = np.isfinite(values_row)
    if mask.sum() < 2:
        return np.nan
    x = xs[mask]
    y = values_row[mask]
    return np.polyfit(x, y, 1)[0]


def _row_std(values_row):
    mask = np.isfinite(values_row)
    if mask.sum() < 2:
        return np.nan
    return np.std(values_row[mask], ddof=0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    n = len(df)

    # 1. mv_in_season_log_change_s1
    req = ["mv_season_start_eur_s1", "mv_season_end_eur_s1"]
    if not _check_columns(df, req):
        start = pd.to_numeric(df[req[0]], errors="coerce")
        end = pd.to_numeric(df[req[1]], errors="coerce")
        valid = (start > 0) & (end > 0) & np.isfinite(start) & np.isfinite(end)
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        ratio[valid] = np.log(end[valid] / start[valid])
        out["mv_in_season_log_change_s1"] = ratio
    else:
        out["mv_in_season_log_change_s1"] = np.nan

    # 2. def_duel_win_trend_slope & def_duel_win_consistency_std
    prefix = "Defensive duels won, %"
    mat, xs = _slot_matrix(df, prefix, suffix_fmt="{}_s{}")
    if mat is not None:
        slopes = np.apply_along_axis(_row_slope, 1, mat, xs) if n else np.array([])
        stds = np.apply_along_axis(_row_std, 1, mat) if n else np.array([])
        out["def_duel_win_trend_slope"] = slopes
        out["def_duel_win_consistency_std"] = stds
    else:
        out["def_duel_win_trend_slope"] = np.nan
        out["def_duel_win_consistency_std"] = np.nan

    # 3. league_tier_movement
    tier_cols = [f"tier_s{k}" for k in range(1, 6)]
    if not _check_columns(df, ["tier_s1"]):
        tier_mat = np.column_stack([
            pd.to_numeric(df[c], errors="coerce").values if c in df.columns
            else np.full(n, np.nan)
            for c in tier_cols
        ]).astype(float)
        movement = np.full(n, np.nan)
        for i in range(n):
            row = tier_mat[i]
            observed = np.where(np.isfinite(row))[0]
            if len(observed) >= 2:
                oldest = observed[-1]
                movement[i] = row[oldest] - row[0] if oldest != 0 else np.nan
        out["league_tier_movement"] = movement
    else:
        out["league_tier_movement"] = np.nan

    # 4. padj_interceptions_trend_slope
    mat, xs = _slot_matrix(df, "PAdj Interceptions")
    if mat is not None:
        out["padj_interceptions_trend_slope"] = np.apply_along_axis(_row_slope, 1, mat, xs)
    else:
        out["padj_interceptions_trend_slope"] = np.nan

    # 5. mean_minutes_per_appearance_observed
    ratios = []
    for k in range(1, 6):
        mcol, acol = f"minutes_s{k}", f"matches_s{k}"
        if mcol in df.columns and acol in df.columns:
            m = pd.to_numeric(df[mcol], errors="coerce")
            a = pd.to_numeric(df[acol], errors="coerce")
            r = pd.Series(np.nan, index=df.index, dtype=float)
            valid = (a > 0) & np.isfinite(m) & np.isfinite(a)
            r[valid] = m[valid] / a[valid]
            ratios.append(r)
    if ratios:
        out["mean_minutes_per_appearance_observed"] = pd.concat(ratios, axis=1).mean(axis=1, skipna=True)
    else:
        out["mean_minutes_per_appearance_observed"] = np.nan

    # 6. mean_injury_days_per_observed_season
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6) if f"inj_days_out_s{k}" in df.columns]
    if inj_cols:
        inj = df[inj_cols].apply(pd.to_numeric, errors="coerce")
        out["mean_injury_days_per_observed_season"] = inj.mean(axis=1, skipna=True)
    else:
        out["mean_injury_days_per_observed_season"] = np.nan

    # 7. successful_progressive_passes_per90_s1
    p1, p2 = "Progressive passes per 90_s1", "Accurate progressive passes, %_s1"
    if not _check_columns(df, [p1, p2]):
        a = pd.to_numeric(df[p1], errors="coerce")
        b = pd.to_numeric(df[p2], errors="coerce")
        out["successful_progressive_passes_per90_s1"] = a * b / 100
    else:
        out["successful_progressive_passes_per90_s1"] = np.nan

    # 8. aerial_wins_per90_s1
    a1, a2 = "Aerial duels per 90_s1", "Aerial duels won, %_s1"
    if not _check_columns(df, [a1, a2]):
        a = pd.to_numeric(df[a1], errors="coerce")
        b = pd.to_numeric(df[a2], errors="coerce")
        out["aerial_wins_per90_s1"] = a * b / 100
    else:
        out["aerial_wins_per90_s1"] = np.nan

    # 9. log_valuation_to_peak_fee_ratio_s1
    req = ["mv_season_end_eur_s1", "tm_prior_max_fee_eur_s1"]
    if not _check_columns(df, req):
        end = pd.to_numeric(df[req[0]], errors="coerce")
        fee = pd.to_numeric(df[req[1]], errors="coerce")
        valid = (end > 0) & (fee > 0) & np.isfinite(end) & np.isfinite(fee)
        r = pd.Series(np.nan, index=df.index, dtype=float)
        r[valid] = np.log(end[valid] / fee[valid])
        out["log_valuation_to_peak_fee_ratio_s1"] = r
    else:
        out["log_valuation_to_peak_fee_ratio_s1"] = np.nan

    # 10. career_moves_per_year_s1
    req = ["tm_prior_move_count_s1", "age_s1"]
    if not _check_columns(df, req):
        moves = pd.to_numeric(df[req[0]], errors="coerce")
        age = pd.to_numeric(df[req[1]], errors="coerce")
        r = pd.Series(np.nan, index=df.index, dtype=float)
        valid = (age > 0) & np.isfinite(age) & np.isfinite(moves)
        r[valid] = moves[valid] / age[valid]
        out["career_moves_per_year_s1"] = r
    else:
        out["career_moves_per_year_s1"] = np.nan

    return out