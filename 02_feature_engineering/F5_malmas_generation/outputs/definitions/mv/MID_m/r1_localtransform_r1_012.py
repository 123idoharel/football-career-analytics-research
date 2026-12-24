def _numeric_col(df, name):
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_percentile_rank(values, tier, index):
    out = pd.Series(np.nan, index=index, dtype=float)
    valid = values.notna() & tier.notna()
    if valid.any():
        ranked = values[valid].groupby(tier[valid]).rank(pct=True)
        out.loc[valid] = ranked.astype(float)
    return out


def _robust_z_progressive(df, prefix_cols, current_col):
    n = len(df)
    result = _nan_series(df)
    if not _has_columns(df, prefix_cols + [current_col]):
        return result
    M = np.column_stack([_numeric_col(df, c).to_numpy() for c in prefix_cols])
    cur = _numeric_col(df, current_col).to_numpy()
    counts = np.sum(~np.isnan(M), axis=1)
    rows = np.where(counts >= 2)[0]
    if rows.size == 0:
        return result
    Ms = M[rows]
    m = np.nanmedian(Ms, axis=1)
    mad = np.nanmedian(np.abs(Ms - m[:, None]), axis=1)
    scale = 1.4826 * mad
    z = np.full(rows.size, np.nan)
    ok = (scale != 0) & ~np.isnan(scale) & ~np.isnan(cur[rows])
    z[ok] = (cur[rows][ok] - m[ok]) / scale[ok]
    result.iloc[rows] = z
    return result


def _output_cv(df, xg_cols, xa_cols):
    n = len(df)
    result = _nan_series(df)
    if not _has_columns(df, xg_cols + xa_cols):
        return result
    XG = np.column_stack([_numeric_col(df, c).to_numpy() for c in xg_cols])
    XA = np.column_stack([_numeric_col(df, c).to_numpy() for c in xa_cols])
    O = XG + XA  # NaN where either component is missing
    counts = np.sum(~np.isnan(O), axis=1)
    rows = np.where(counts >= 2)[0]
    if rows.size == 0:
        return result
    Os = O[rows]
    mean = np.nanmean(Os, axis=1)
    sd = np.nanstd(Os, axis=1, ddof=1)
    cv = np.full(rows.size, np.nan)
    ok = (mean != 0) & ~np.isnan(mean)
    cv[ok] = sd[ok] / mean[ok]
    result.iloc[rows] = cv
    return result


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Percentile of ln(market value) within tier
    f1 = _nan_series(df)
    if _has_columns(df, ["mv_season_end_eur_s1", "tier_s1"]):
        mv = _numeric_col(df, "mv_season_end_eur_s1")
        tier = df["tier_s1"]
        log_mv = pd.Series(np.nan, index=df.index, dtype=float)
        pos = mv > 0
        log_mv[pos] = np.log(mv[pos])
        f1 = _tier_percentile_rank(log_mv, tier, df.index)
    out["mv_percentile_within_tier_s1"] = f1

    # 2. Percentile of (xG + xA) per 90 within tier
    f2 = _nan_series(df)
    if _has_columns(df, ["xG per 90_s1", "xA per 90_s1", "tier_s1"]):
        xg = _numeric_col(df, "xG per 90_s1")
        xa = _numeric_col(df, "xA per 90_s1")
        output = xg + xa
        f2 = _tier_percentile_rank(output, df["tier_s1"], df.index)
    out["output_percentile_within_tier_s1"] = f2

    # 3. Log of market value level
    f3 = _nan_series(df)
    if _has_columns(df, ["mv_season_end_eur_s1"]):
        mv = _numeric_col(df, "mv_season_end_eur_s1")
        pos = mv > 0
        f3[pos] = np.log(mv[pos])
    out["log_mv_season_end_level_s1"] = f3

    # 4. Robust z-score of progressive passes vs career median
    out["progressive_passes_robust_z_s1"] = _robust_z_progressive(
        df,
        [f"Progressive passes per 90_s{k}" for k in range(1, 6)],
        "Progressive passes per 90_s1",
    )

    # 5. Coefficient of variation of xG + xA across observed seasons
    out["output_cv_observed"] = _output_cv(
        df,
        [f"xG per 90_s{k}" for k in range(1, 6)],
        [f"xA per 90_s{k}" for k in range(1, 6)],
    )

    # 6. Pre-peak years remaining (peak age 27, clipped at 0)
    f6 = _nan_series(df)
    if _has_columns(df, ["age_s1"]):
        age = _numeric_col(df, "age_s1")
        f6 = (27.0 - age).clip(lower=0)
    out["pre_peak_years_remaining_s1"] = f6

    # 7. Signed club tier move between seasons 1 and 2
    f7 = _nan_series(df)
    if _has_columns(df, ["club_tier_s1", "club_tier_s2"]):
        t1 = _numeric_col(df, "club_tier_s1")
        t2 = _numeric_col(df, "club_tier_s2")
        f7 = t2 - t1
    out["club_tier_move_s1_s2"] = f7

    # 8. log1p of touches in box per 90
    f8 = _nan_series(df)
    if _has_columns(df, ["Touches in box per 90_s1"]):
        tb = _numeric_col(df, "Touches in box per 90_s1")
        valid = tb >= 0
        f8[valid] = np.log1p(tb[valid])
    out["box_touches_log1p_s1"] = f8

    # 9. Tail outlier flag for market value (above population 99th percentile)
    f9 = _nan_series(df)
    if _has_columns(df, ["mv_season_end_eur_s1"]):
        mv = _numeric_col(df, "mv_season_end_eur_s1")
        if mv.notna().any():
            threshold = mv.quantile(0.99)
            known = mv.notna()
            f9[known] = (mv[known] > threshold).astype(float)
    out["valuation_tail_outlier_flag_s1"] = f9

    return out