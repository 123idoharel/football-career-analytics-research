def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, metric):
    cols = [f"{metric}_s{k}" for k in range(1, 6)]
    return np.column_stack([_numeric_column(df, c).to_numpy() for c in cols])


def _row_slope(values):
    slots = np.arange(1, 6, dtype=float)
    mask = ~np.isnan(values)
    if mask.sum() < 2:
        return np.nan
    x = -slots[mask]
    y = values[mask]
    return float(np.polyfit(x, y, 1)[0])


def _slope_feature(df, metric):
    matrix = _slot_matrix(df, metric)
    return pd.Series(
        [_row_slope(matrix[i]) for i in range(matrix.shape[0])],
        index=df.index,
        dtype=float,
    )


def _coefficient_of_variation(df, metric):
    matrix = _slot_matrix(df, metric)
    result = np.full(matrix.shape[0], np.nan, dtype=float)
    for i in range(matrix.shape[0]):
        vals = matrix[i][~np.isnan(matrix[i])]
        if vals.size < 2:
            continue
        mean = vals.mean()
        if mean > 0:
            result[i] = vals.std(ddof=0) / mean
    return pd.Series(result, index=df.index, dtype=float)


def _mean_observed(df, metric):
    matrix = _slot_matrix(df, metric)
    counts = (~np.isnan(matrix)).sum(axis=1)
    sums = np.nansum(matrix, axis=1)
    result = np.where(counts > 0, sums / np.maximum(counts, 1), np.nan)
    return pd.Series(result, index=df.index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # def_duel_win_trend
    required = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    if all(c in df.columns for c in required):
        out["def_duel_win_trend"] = _slope_feature(df, "Defensive duels won, %")
    else:
        out["def_duel_win_trend"] = pd.Series(np.nan, index=df.index, dtype=float)

    # prog_pass_volume_trend
    required = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    if all(c in df.columns for c in required):
        out["prog_pass_volume_trend"] = _slope_feature(df, "Progressive passes per 90")
    else:
        out["prog_pass_volume_trend"] = pd.Series(np.nan, index=df.index, dtype=float)

    # padj_interception_cv
    required = [f"PAdj Interceptions_s{k}" for k in range(1, 6)]
    if all(c in df.columns for c in required):
        out["padj_interception_cv"] = _coefficient_of_variation(df, "PAdj Interceptions")
    else:
        out["padj_interception_cv"] = pd.Series(np.nan, index=df.index, dtype=float)

    # mean_minutes_observed
    required = [f"minutes_s{k}" for k in range(1, 6)]
    if all(c in df.columns for c in required):
        out["mean_minutes_observed"] = _mean_observed(df, "minutes")
    else:
        out["mean_minutes_observed"] = pd.Series(np.nan, index=df.index, dtype=float)

    # injury_days_per_match_s1
    inj = _numeric_column(df, "inj_days_out_s1")
    matches = _numeric_column(df, "matches_s1")
    valid = inj.notna() & matches.notna() & (matches != 0)
    injury = pd.Series(np.nan, index=df.index, dtype=float)
    injury.loc[valid] = inj.loc[valid] / matches.loc[valid]
    out["injury_days_per_match_s1"] = injury

    # league_tier_step_up
    t1 = _numeric_column(df, "tier_s1")
    t2 = _numeric_column(df, "tier_s2")
    out["league_tier_step_up"] = t2 - t1

    # club_tier_step_up
    c1 = _numeric_column(df, "club_tier_s1")
    c2 = _numeric_column(df, "club_tier_s2")
    out["club_tier_step_up"] = c2 - c1

    # log_mv_start_momentum
    mv1 = _numeric_column(df, "mv_start_eur_s1")
    mv2 = _numeric_column(df, "mv_start_eur_s2")
    valid_mv = mv1.notna() & mv2.notna() & (mv1 > 0) & (mv2 > 0)
    momentum = pd.Series(np.nan, index=df.index, dtype=float)
    momentum.loc[valid_mv] = np.log(mv1.loc[valid_mv] / mv2.loc[valid_mv])
    out["log_mv_start_momentum"] = momentum

    return out[[
        "def_duel_win_trend",
        "prog_pass_volume_trend",
        "padj_interception_cv",
        "mean_minutes_observed",
        "injury_days_per_match_s1",
        "league_tier_step_up",
        "club_tier_step_up",
        "log_mv_start_momentum",
    ]]