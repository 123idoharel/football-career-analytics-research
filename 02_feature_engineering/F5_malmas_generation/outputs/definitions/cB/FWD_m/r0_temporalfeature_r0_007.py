def _numeric_matrix(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in cols]
    )


def _row_ols_slope(Y, x_base, mask):
    n = Y.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        m = mask[i]
        if m.sum() < 2:
            continue
        x = x_base[m]
        y = Y[i, m]
        xm = x.mean()
        ym = y.mean()
        var_x = np.mean((x - xm) ** 2)
        if var_x == 0:
            continue
        cov_xy = np.mean((x - xm) * (y - ym))
        out[i] = cov_xy / var_x
    return out


def _row_nanmean(M, valid):
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    out = np.full(M.shape[0], np.nan)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    n = len(df)
    slots = range(1, 6)
    x_neg = -np.arange(1, 6, dtype=float)

    # 1. Non-penalty goals per 90 trend slope
    base1 = [f"Non-penalty goals per 90_s{k}" for k in slots]
    if all(c in df.columns for c in base1):
        Y = _numeric_matrix(df, "Non-penalty goals per 90")
        result["non_penalty_goals_per90_trend_slope"] = _row_ols_slope(
            Y, x_neg, ~np.isnan(Y)
        )
    else:
        result["non_penalty_goals_per90_trend_slope"] = np.nan

    # 2. Finishing overperformance mean
    g_cols = [f"Goals per 90_s{k}" for k in slots]
    x_cols = [f"xG per 90_s{k}" for k in slots]
    if all(c in df.columns for c in g_cols + x_cols):
        G = _numeric_matrix(df, "Goals per 90")
        XG = _numeric_matrix(df, "xG per 90")
        D = G - XG
        result["finishing_overperformance_mean"] = _row_nanmean(D, ~np.isnan(D))
    else:
        result["finishing_overperformance_mean"] = np.nan

    # 3. Log market value start trend slope
    mv_cols = [f"mv_start_eur_s{k}" for k in slots]
    if all(c in df.columns for c in mv_cols):
        MV = _numeric_matrix(df, "mv_start_eur")
        valid = (~np.isnan(MV)) & (MV > 0)
        safe = np.where(valid, MV, 1.0)
        LogMV = np.where(valid, np.log(safe), np.nan)
        result["log_market_value_start_trend_slope"] = _row_ols_slope(LogMV, x_neg, valid)
    else:
        result["log_market_value_start_trend_slope"] = np.nan

    # 4. In-season valuation growth (log ratio)
    if "mv_start_eur_s1" in df.columns and "mv_end_eur_s1" in df.columns:
        start = pd.to_numeric(df["mv_start_eur_s1"], errors="coerce")
        end = pd.to_numeric(df["mv_end_eur_s1"], errors="coerce")
        ok = (start > 0) & (end > 0)
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        if ok.any():
            ratio[ok] = np.log(end[ok].to_numpy() / start[ok].to_numpy())
        result["in_season_valuation_growth_log"] = ratio
    else:
        result["in_season_valuation_growth_log"] = np.nan

    # 5. League tier ascent
    if "tier_s1" in df.columns and "tier_s2" in df.columns:
        t1 = pd.to_numeric(df["tier_s1"], errors="coerce")
        t2 = pd.to_numeric(df["tier_s2"], errors="coerce")
        result["league_tier_ascent"] = (t2 - t1).astype(float)
    else:
        result["league_tier_ascent"] = np.nan

    # 6. Expected goals per shot (s1)
    if "xG per 90_s1" in df.columns and "Shots per 90_s1" in df.columns:
        xg = pd.to_numeric(df["xG per 90_s1"], errors="coerce")
        sh = pd.to_numeric(df["Shots per 90_s1"], errors="coerce")
        ok = sh > 0
        val = pd.Series(np.nan, index=df.index, dtype=float)
        if ok.any():
            val[ok] = xg[ok].to_numpy() / sh[ok].to_numpy()
        result["expected_goals_per_shot_s1"] = val
    else:
        result["expected_goals_per_shot_s1"] = np.nan

    # 7. xA per 90 trend slope
    xa_cols = [f"xA per 90_s{k}" for k in slots]
    if all(c in df.columns for c in xa_cols):
        XA = _numeric_matrix(df, "xA per 90")
        result["xa_per90_trend_slope"] = _row_ols_slope(XA, x_neg, ~np.isnan(XA))
    else:
        result["xa_per90_trend_slope"] = np.nan

    # 8. Minutes per appearance (observed, pooled)
    min_cols = [f"minutes_s{k}" for k in slots]
    mat_cols = [f"matches_s{k}" for k in slots]
    if all(c in df.columns for c in min_cols + mat_cols):
        M = _numeric_matrix(df, "minutes")
        A = _numeric_matrix(df, "matches")
        obs = (~np.isnan(M)) & (~np.isnan(A))
        sum_min = np.where(obs, M, 0.0).sum(axis=1)
        sum_mat = np.where(obs, A, 0.0).sum(axis=1)
        out = np.full(n, np.nan)
        ok = obs.any(axis=1) & (sum_mat > 0)
        out[ok] = sum_min[ok] / sum_mat[ok]
        result["minutes_per_appearance_observed"] = out
    else:
        result["minutes_per_appearance_observed"] = np.nan

    # 9. Injury days out mean (observed)
    inj_cols = [f"inj_days_out_s{k}" for k in slots]
    if all(c in df.columns for c in inj_cols):
        INJ = _numeric_matrix(df, "inj_days_out")
        result["injury_days_out_mean_observed"] = _row_nanmean(INJ, ~np.isnan(INJ))
    else:
        result["injury_days_out_mean_observed"] = np.nan

    # 10. Duels won consistency (population std, ddof=0)
    duel_cols = [f"Duels won, %_s{k}" for k in slots]
    if all(c in df.columns for c in duel_cols):
        D = _numeric_matrix(df, "Duels won, %")
        valid = ~np.isnan(D)
        cnt = valid.sum(axis=1)
        mean = _row_nanmean(D, valid)
        dev2 = np.where(valid, (D - np.where(np.isnan(mean), 0.0, mean)[:, None]) ** 2, 0.0)
        out = np.full(n, np.nan)
        ok = cnt >= 2
        out[ok] = np.sqrt(dev2[ok].sum(axis=1) / cnt[ok])
        result["duels_won_consistency_std"] = out
    else:
        result["duels_won_consistency_std"] = np.nan

    return result[[
        "non_penalty_goals_per90_trend_slope",
        "finishing_overperformance_mean",
        "log_market_value_start_trend_slope",
        "in_season_valuation_growth_log",
        "league_tier_ascent",
        "expected_goals_per_shot_s1",
        "xa_per90_trend_slope",
        "minutes_per_appearance_observed",
        "injury_days_out_mean_observed",
        "duels_won_consistency_std",
    ]]