def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _missing_base_columns(df, required):
    return [c for c in required if c not in df.columns]


def _product_pct(df, rate_col, pct_col):
    rate = _numeric_column(df, rate_col)
    pct = _numeric_column(df, pct_col)
    return rate * pct / 100.0


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _group_pct_rank(df, group_col, value_col):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if group_col not in df.columns or value_col not in df.columns:
        return out
    groups = df[group_col]
    values = _numeric_column(df, value_col)
    mask = groups.notna() & values.notna()
    if mask.any():
        ranked = values[mask].groupby(groups[mask]).rank(pct=True)
        out.loc[mask] = ranked
    return out


def compute_derived_features(df):
    """
    Derive defensive-profile features from the input DataFrame.
    Returns a DataFrame containing only the derived features,
    indexed like the input. Missing values are left as NaN.
    """
    features = {}

    # 1. Completed progressive passes per 90
    features["completed_progressive_passes_per_90"] = _product_pct(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )

    # 2. Ground defensive duels won per 90
    features["defensive_duels_won_per_90"] = _product_pct(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    # 3. Share of crosses completed from deep (within 20 m of goal)
    deep = _numeric_column(df, "Deep completed crosses per 90")
    crosses = _numeric_column(df, "Crosses per 90")
    features["deep_cross_share_of_crosses"] = _safe_ratio(deep, crosses)

    # 4. Attacking duels won per 90
    features["offensive_duels_won_per_90"] = _product_pct(
        df, "Offensive duels per 90", "Offensive duels won, %"
    )

    # 5. Percentile rank of successful defensive actions within club tier
    features["defensive_actions_pct_rank_within_club_tier"] = _group_pct_rank(
        df, "club_tier", "Successful defensive actions per 90"
    )

    # 6. Log of end-of-season market valuation (positive values only)
    mv = _numeric_column(df, "mv_season_end_eur")
    features["log_mv_season_end_eur"] = np.log(mv.where(mv > 0))

    # 7. Percentile rank of duels per 90 within tier
    features["duel_volume_pct_rank_within_tier"] = _group_pct_rank(
        df, "tier", "Duels per 90"
    )

    # 8. log1p of dribbles per 90 (inputs must be > -1)
    dribbles = _numeric_column(df, "Dribbles per 90")
    features["log1p_dribbles_per_90"] = np.log1p(dribbles.where(dribbles > -1))

    # 9. Interceptions per total duel
    interceptions = _numeric_column(df, "Interceptions per 90")
    duels = _numeric_column(df, "Duels per 90")
    features["interceptions_per_duel"] = _safe_ratio(interceptions, duels)

    return pd.DataFrame(features, index=df.index)