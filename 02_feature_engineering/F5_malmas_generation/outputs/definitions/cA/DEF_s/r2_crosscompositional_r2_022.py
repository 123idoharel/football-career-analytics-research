def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _pct_rank_within_group(values, groups):
    v = values.reset_index(drop=True)
    g = groups.reset_index(drop=True)
    ranks = v.groupby(g).rank(pct=True)
    counts = v.groupby(g).transform("count")
    ranks = ranks.where((counts >= 2) & v.notna())
    ranks.index = values.index
    return ranks


def _product_with_pct(df, volume_col, pct_col):
    vol = _numeric_col(df, volume_col)
    pct = _numeric_col(df, pct_col)
    if vol is None or pct is None:
        return _nan_series(df)
    return vol * (pct / 100)


def build_derived_features(df):
    out = {}

    # 1. Percentile rank of successful defensive actions within tier
    sda = _numeric_col(df, "Successful defensive actions per 90")
    tier = df["tier"] if "tier" in df.columns else None
    if sda is None or tier is None:
        out["successful_defensive_actions_pct_rank_within_tier"] = _nan_series(df)
    else:
        out["successful_defensive_actions_pct_rank_within_tier"] = _pct_rank_within_group(sda, tier)

    # 2. Effective defensive duel wins per 90
    out["defensive_duels_won_per_90"] = _product_with_pct(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    # 3. Progressive carrying volume weighted by dribble success
    out["progressive_carries_with_dribble_success"] = _product_with_pct(
        df, "Progressive runs per 90", "Successful dribbles, %"
    )

    # 4. Effective offensive duel wins per 90
    out["offensive_duels_won_per_90"] = _product_with_pct(
        df, "Offensive duels per 90", "Offensive duels won, %"
    )

    # 5. Effective completed long passes per 90
    out["completed_long_passes_per_90"] = _product_with_pct(
        df, "Long passes per 90", "Accurate long passes, %"
    )

    # 6. Market value per successful defensive action
    mv = _numeric_col(df, "mv_end_eur")
    if mv is None or sda is None:
        out["market_value_per_defensive_action"] = _nan_series(df)
    else:
        denom = sda.where(sda != 0)
        ratio = mv / denom
        out["market_value_per_defensive_action"] = ratio.where(np.isfinite(ratio))

    # 7. Log market value minus tier median log market value
    if mv is None or tier is None:
        out["log_mv_end_minus_tier_median"] = _nan_series(df)
    else:
        log_mv = np.log(mv.where(mv > 0))
        lv = log_mv.reset_index(drop=True)
        g = tier.reset_index(drop=True)
        tier_median = lv.groupby(g).transform("median")
        tier_median.index = log_mv.index
        diff = log_mv - tier_median
        out["log_mv_end_minus_tier_median"] = diff.where(np.isfinite(diff))

    # 8. Percentile rank of progressive passes within tier
    pp = _numeric_col(df, "Progressive passes per 90")
    if pp is None or tier is None:
        out["progressive_passes_pct_rank_within_tier"] = _nan_series(df)
    else:
        out["progressive_passes_pct_rank_within_tier"] = _pct_rank_within_group(pp, tier)

    # 9. Effective accurate right-flank crosses per 90
    out["completed_right_flank_crosses_per_90"] = _product_with_pct(
        df, "Crosses from right flank per 90", "Accurate crosses from right flank, %"
    )

    return pd.DataFrame(out, index=df.index)