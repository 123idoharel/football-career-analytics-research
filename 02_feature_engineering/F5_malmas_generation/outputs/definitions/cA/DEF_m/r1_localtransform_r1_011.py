def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _group_key(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=object)
    return df[col]


def _slot_frame(df, template, slots):
    cols = [template.format(s) for s in slots]
    present = [c for c in cols if c in df.columns]
    out = pd.DataFrame(index=df.index)
    for c in cols:
        out[c] = pd.to_numeric(df[c], errors="coerce").astype(float) if c in df.columns else np.nan
    return out


def _within_tier_percentile(df, value_col, tier_col):
    values = _numeric_column(df, value_col)
    tiers = _group_key(df, tier_col)
    valid = values.notna() & tiers.notna()
    result = pd.Series(np.nan, index=df.index, dtype=float)
    if valid.any():
        ranks = values[valid].groupby(tiers[valid]).rank(pct=True, na_option="keep")
        result.loc[valid] = ranks.astype(float)
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Within-tier percentile of PAdj Interceptions_s1
    out["padj_interceptions_s1_tier_percentile"] = _within_tier_percentile(
        df, "PAdj Interceptions_s1", "tier_s1"
    )

    # 2. Within-tier percentile of Defensive duels won, %_s1
    out["defensive_duel_won_pct_s1_tier_percentile"] = _within_tier_percentile(
        df, "Defensive duels won, %_s1", "tier_s1"
    )

    # 3. Dispersion (population std) of Interceptions per 90 across slots
    inter = _slot_frame(df, "Interceptions per 90_s{}", range(1, 6))
    inter_count = inter.notna().sum(axis=1)
    inter_std = inter.std(axis=1, ddof=0, skipna=True)
    out["interceptions_per_90_dispersion"] = inter_std.where(inter_count >= 2)

    # 4. Log-ratio trend of successful defensive actions (s1 vs s2)
    s1 = _numeric_column(df, "Successful defensive actions per 90_s1")
    s2 = _numeric_column(df, "Successful defensive actions per 90_s2")
    valid_trend = s1.notna() & s2.notna() & (s1 > 0) & (s2 > 0)
    trend = pd.Series(np.nan, index=df.index, dtype=float)
    trend.loc[valid_trend] = np.log(s1[valid_trend]) - np.log(s2[valid_trend])
    out["successful_defensive_actions_log_trend"] = trend

    # 5. Yellow card outlier flag (90th percentile threshold on available population)
    yc = _numeric_column(df, "Yellow cards per 90_s1")
    yc_valid = yc.dropna()
    flag = pd.Series(np.nan, index=df.index, dtype=float)
    if len(yc_valid) > 0:
        threshold = yc_valid.quantile(0.9)
        observed = yc.notna()
        flag.loc[observed] = (yc[observed] > threshold).astype(float)
    out["yellow_card_risk_outlier_flag"] = flag

    # 6. Progressive carry share
    runs = _numeric_column(df, "Progressive runs per 90_s1")
    passes = _numeric_column(df, "Progressive passes per 90_s1")
    denom = runs + passes
    share = pd.Series(np.nan, index=df.index, dtype=float)
    valid_share = runs.notna() & passes.notna() & (denom != 0)
    share.loc[valid_share] = runs[valid_share] / denom[valid_share]
    out["progressive_carry_share"] = share

    # 7. Peak Defensive duels won, % across observed seasons
    duels = _slot_frame(df, "Defensive duels won, %_s{}", range(1, 6))
    out["defensive_duel_won_peak"] = duels.max(axis=1, skipna=True)

    return out