def _get_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get_matrix(df, template, slots=(1, 2, 3, 4, 5)):
    cols = [_get_col(df, template.format(k=k)).to_numpy(dtype="float64") for k in slots]
    return np.column_stack(cols)


def _is_pos(v):
    return (not np.isnan(v)) and v > 0


def _log_growth_per_season(M):
    out = np.full(M.shape[0], np.nan)
    for r in range(M.shape[0]):
        idx = [j for j in range(M.shape[1]) if _is_pos(M[r, j])]
        if len(idx) < 2:
            continue
        new_val = M[r, idx[0]]
        old_val = M[r, idx[-1]]
        out[r] = (math.log(new_val) - math.log(old_val)) / (len(idx) - 1)
    return out


def _save_rate_slope(M):
    out = np.full(M.shape[0], np.nan)
    slots = np.arange(1, M.shape[1] + 1, dtype="float64")
    x_all = -slots
    for r in range(M.shape[0]):
        mask = ~np.isnan(M[r])
        if mask.sum() < 2:
            continue
        x = x_all[mask]
        y = M[r, mask]
        x_mean = x.mean()
        y_mean = y.mean()
        denom = np.sum((x - x_mean) ** 2)
        if denom == 0:
            continue
        out[r] = np.sum((x - x_mean) * (y - y_mean)) / denom
    return out


def _tier_movement(M):
    out = np.full(M.shape[0], np.nan)
    for r in range(M.shape[0]):
        idx = [j for j in range(M.shape[1]) if not np.isnan(M[r, j])]
        if len(idx) < 2:
            continue
        out[r] = M[r, idx[0]] - M[r, idx[-1]]
    return out


def _mean_observed(M):
    out = np.full(M.shape[0], np.nan)
    for r in range(M.shape[0]):
        vals = [v for v in M[r] if not np.isnan(v)]
        if len(vals) == 0:
            continue
        out[r] = sum(vals) / len(vals)
    return out


def _conceded_vs_xg_gap_mean(C, X):
    out = np.full(C.shape[0], np.nan)
    for r in range(C.shape[0]):
        diffs = [C[r, j] - X[r, j] for j in range(C.shape[1])
                 if not np.isnan(C[r, j]) and not np.isnan(X[r, j])]
        if len(diffs) == 0:
            continue
        out[r] = sum(diffs) / len(diffs)
    return out


def _long_pass_share_mean(L, P):
    out = np.full(L.shape[0], np.nan)
    for r in range(L.shape[0]):
        shares = [L[r, j] / P[r, j] for j in range(L.shape[1])
                  if not np.isnan(L[r, j]) and not np.isnan(P[r, j]) and P[r, j] > 0]
        if len(shares) == 0:
            continue
        out[r] = sum(shares) / len(shares)
    return out


def _minutes_per_match(MIN, MAT):
    out = np.full(MIN.shape[0], np.nan)
    for r in range(MIN.shape[0]):
        total_min = 0.0
        total_mat = 0.0
        for j in range(MIN.shape[1]):
            if np.isnan(MIN[r, j]) or np.isnan(MAT[r, j]):
                continue
            total_min += MIN[r, j]
            total_mat += MAT[r, j]
        if total_mat > 0:
            out[r] = total_min / total_mat
    return out


def _log_change_two_points(start, end):
    out = np.full(len(start), np.nan)
    for r in range(len(start)):
        s, e = start[r], end[r]
        if _is_pos(s) and _is_pos(e):
            out[r] = math.log(e) - math.log(s)
    return out


def build_derived_features(df):
    n = len(df)
    index = df.index
    result = {}

    mv_end = _get_matrix(df, "mv_season_end_eur_s{k}")
    result["log_mv_end_growth_per_season"] = _log_growth_per_season(mv_end)

    save_rate = _get_matrix(df, "Save rate, %_s{k}")
    result["save_rate_trend_slope"] = _save_rate_slope(save_rate)

    tier = _get_matrix(df, "tier_s{k}")
    result["tier_movement_since_oldest"] = _tier_movement(tier)

    prevented = _get_matrix(df, "Prevented goals per 90_s{k}")
    result["prevented_goals_mean_observed"] = _mean_observed(prevented)

    conceded = _get_matrix(df, "Conceded goals per 90_s{k}")
    xg_against = _get_matrix(df, "xG against per 90_s{k}")
    result["goals_conceded_vs_xg_gap_mean"] = _conceded_vs_xg_gap_mean(conceded, xg_against)

    long_passes = _get_matrix(df, "Long passes per 90_s{k}")
    passes = _get_matrix(df, "Passes per 90_s{k}")
    result["long_pass_share_mean_observed"] = _long_pass_share_mean(long_passes, passes)

    minutes = _get_matrix(df, "minutes_s{k}")
    matches = _get_matrix(df, "matches_s{k}")
    result["minutes_per_match_observed"] = _minutes_per_match(minutes, matches)

    inj = _get_matrix(df, "inj_days_out_s{k}")
    result["injury_days_mean_observed"] = _mean_observed(inj)

    mv_start_s1 = _get_col(df, "mv_season_start_eur_s1").to_numpy(dtype="float64")
    mv_end_s1 = _get_col(df, "mv_season_end_eur_s1").to_numpy(dtype="float64")
    result["log_mv_season_change_s1"] = _log_change_two_points(mv_start_s1, mv_end_s1)

    result["save_rate_mean_observed"] = _mean_observed(save_rate)

    feature_order = [
        "log_mv_end_growth_per_season",
        "save_rate_trend_slope",
        "tier_movement_since_oldest",
        "prevented_goals_mean_observed",
        "goals_conceded_vs_xg_gap_mean",
        "long_pass_share_mean_observed",
        "minutes_per_match_observed",
        "injury_days_mean_observed",
        "log_mv_season_change_s1",
        "save_rate_mean_observed",
    ]
    return pd.DataFrame({name: result[name] for name in feature_order}, index=index)