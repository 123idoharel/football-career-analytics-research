def _slope_over_slots(values_by_slot, slots, df_index, ):
    pass


def _ols_slope_row_matrix(Y, X_neg_k, mask):
    # Y: (n, 5) float array with NaN for missing
    # X_neg_k: (5,) array of x_k = -k
    # mask: (n, 5) boolean array of valid observations
    n = Y.shape[0]
    out = np.full(n, np.nan)
    x_base = X_neg_k.astype(float)
    for i in range(n):
        m = mask[i]
        cnt = m.sum()
        if cnt < 2:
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


def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _stack(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    return np.column_stack([_col(df, c).to_numpy(dtype=float) for c in cols])


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    slots = np.arange(1, 6)
    x_neg = -slots.astype(float)

    # 1. Non-penalty goals per 90 trend slope
    base1 = ["Non-penalty goals per 90_s%d" % k for k in slots]
    if all(c in df.columns for c in base1):
        Y = _stack_cols = np.column_stack(
            [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in base1]
        )
        mask = ~np.isnan(Y)
        result["non_penalty_goals_per90_trend_slope"] = _ols_slope_row_matrix(Y, x_neg, mask)
    else:
        result["non_penalty_goals_per90_trend_slope"] = np.nan

    # 2. Finishing overperformance mean
    g_cols = ["Goals per 90_s%d" % k for k in slots]
    x_cols = ["xG per 90_s%d" % k for k in slots]
    if all(c in df.columns for c in g_cols + x_cols):
        G = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in g_cols])
        XG = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in x_cols])
        D = G - XG
        with np.errstate(all="ignore"):
            result["finishing_overperformance_mean"] = np.where(
                np.isnan(D).all(axis=1), np.nan, np.nanmean(np.where(np.isnan(D), np.nan, D), axis=1)
            )
    else:
        result["finishing_overperformance_mean"] = np.nan

    # 3. Log market value start trend slope
    mv_cols = ["mv_start_eur_s%d" % k for k in slots]
    if all(c in df.columns for c in mv_cols):
        MV = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in mv_cols])
        valid = (~np.isnan(MV)) & (MV > 0)
        with np.errstate(all="ignore", invalid="ignore", divide="ignore"):
            LogMV = np.where(valid, np.log(np.where(valid, MV, 1.0)), np.nan)
        result["log_market_value_start_trend_slope"] = _ols_slope_row_matrix(LogMV, x_neg, valid)
    else:
        result["log_market_value_start_trend_slope"] = np.nan

    # 4. In-season valuation growth (log ratio)
    if "mv_start_eur_s1" in df.columns and "mv_end_eur_s1" in df.columns:
        start = pd.to_numeric(df["mv_start_eur_s1"], errors="coerce")
        end = pd.to_numeric(df["mv_end_eur_s1"], errors="coerce")
        ok = start.notna() & end.notna() & (start > 0) & (end > 0)
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        ratio[ok] = np.log(end[ok] / start[ok])
        result["in_season_valuation_growth_log"] = ratio
    else:
        result["in_season_valuation_growth_log"] = np.nan

    # 5. League tier ascent
    if "tier_s1" in df.columns and "tier_s2" in df.columns:
        t1 = pd.to_numeric(df["tier_s1"], errors="coerce")
        t2 = pd.to_numeric(df["tier_s2"], errors="coerce")
        result["league_tier_ascent"] = t2 - t1
    else:
        result["league_tier_ascent"] = np.nan

    # 6. Expected goals per shot (s1)
    if "xG per 90_s1" in df.columns and "Shots per 90_s1" in df.columns:
        xg = pd.to_numeric(df["xG per 90_s1"], errors="coerce")
        sh = pd.to_numeric(df["Shots per 90_s1"], errors="coerce")
        ok = sh.notna() & (sh > 0)
        val = pd.Series(np.nan, index=df.index, dtype=float)
        val[ok] = xg[ok] / sh[ok]
        result["expected_goals_per_shot_s1"] = val
    else:
        result["expected_goals_per_shot_s1"] = np.nan

    # 7. xA per 90 trend slope
    xa_cols = ["xA per 90_s%d" % k for k in slots]
    if all(c in df.columns for c in xa_cols):
        XA = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in xa_cols])
        result["xa_per90_trend_slope"] = _ols_slope_row_matrix(XA, x_neg, ~np.isnan(XA))
    else:
        result["xa_per90_trend_slope"] = np.nan

    # 8. Minutes per appearance (observed, pooled)
    min_cols = ["minutes_s%d" % k for k in slots]
    mat_cols = ["matches_s%d" % k for k in slots]
    if all(c in df.columns for c in min_cols + mat_cols):
        M = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in min_cols])
        A = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in mat_cols])
        obs = ~np.isnan(M) & ~np.isnan(A)
        sum_min = np.where(obs, M, 0.0).sum(axis=1)
        sum_mat = np.where(obs, A, 0.0).sum(axis=1)
        out = np.full(len(df), np.nan)
        ok = (sum_mat > 0) & obs.any(axis=1)
        out[ok] = sum_min[ok] / sum_mat[ok]
        result["minutes_per_appearance_observed"] = out
    else:
        result["minutes_per_appearance_observed"] = np.nan

    # 9. Injury days out mean (observed)
    inj_cols = ["inj_days_out_s%d" % k for k in slots]
    if all(c in df.columns for c in inj_cols):
        INJ = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in inj_cols])
        with np.errstate(all="ignore"):
            result["injury_days_out_mean_observed"] = np.nanmean(INJ, axis=1)
    else:
        result["injury_days_out_mean_observed"] = np.nan

    # 10. Duels won consistency (population std)
    duel_cols = ["Duels won, %%_s%d" % k for k in slots]
    duel_cols = ["Duels won, %_s%d" % k for k in slots]
    if all(c in df.columns for c in duel_cols):
        D = np.column_stack([pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in duel_cols])
        cnt = (~np.isnan(D)).sum(axis=1)
        with np.errstate(all="ignore"):
            sd = np.nanstd(D, axis=1, ddof=0)
        result["duels_won_consistency_std"] = np.where(cnt >= 2, sd, np.nan)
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