def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _tier_pct_rank(df, value_col, group_col):
    values = _numeric_column(df, value_col)
    if group_col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    groups = df[group_col]
    ranked = values.groupby(groups, dropna=False).rank(pct=True, na_option="keep")
    return ranked.astype(float)


def derive_features(df):
    out = {}

    # 1. xg_per90_pct_rank_within_tier
    out["xg_per90_pct_rank_within_tier"] = _tier_pct_rank(df, "xG per 90", "tier")

    # 2. xg_per_shot
    xg90 = _numeric_column(df, "xG per 90")
    shots90 = _numeric_column(df, "Shots per 90")
    out["xg_per_shot"] = _safe_divide(xg90, shots90)

    # 3. finishing_over_expectation
    goals_np90 = _numeric_column(df, "Non-penalty goals per 90")
    out["finishing_over_expectation"] = goals_np90 - xg90

    # 4. log_mv_start
    mv_start = _numeric_column(df, "mv_start_eur")
    out["log_mv_start"] = np.log1p(mv_start.where(mv_start > -1))

    # 5. minutes_per_appearance
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    out["minutes_per_appearance"] = _safe_divide(minutes, matches)

    # 6. log_valuation_growth
    mv_end = _numeric_column(df, "mv_end_eur")
    valid = mv_start.where(mv_start > 0) .notna() & mv_end.where(mv_end > 0).notna()
    ratio = (mv_end.where(mv_end > 0)) / (mv_start.where(mv_start > 0))
    growth = pd.Series(np.nan, index=df.index, dtype=float)
    growth[valid] = np.log(ratio[valid])
    out["log_valuation_growth"] = growth

    # 7. long_injury_flag
    inj = _numeric_column(df, "inj_max_days")
    flag = (inj > 60).astype(float)
    flag[inj.isna()] = np.nan
    out["long_injury_flag"] = flag

    # 8. attacking_actions_pct_rank_within_tier
    out["attacking_actions_pct_rank_within_tier"] = _tier_pct_rank(
        df, "Successful attacking actions per 90", "tier"
    )

    # 9. head_goal_share
    head90 = _numeric_column(df, "Head goals per 90")
    goals90 = _numeric_column(df, "Goals per 90")
    out["head_goal_share"] = _safe_divide(head90, goals90)

    return pd.DataFrame(out, index=df.index)