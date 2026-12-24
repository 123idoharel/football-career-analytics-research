def _numeric_column(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _group_zscore(values, groups):
    grouped = values.groupby(groups)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    z = (values - mean) / std
    valid = std.notna() & (std != 0) & values.notna()
    return z.where(valid)


def _missing_feature(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    def_actions = _numeric_column(df, "Successful defensive actions per 90")
    tier = df["tier"] if "tier" in df.columns else None
    club_tier = df["club_tier"] if "club_tier" in df.columns else None
    pass_len = _numeric_column(df, "Average pass length, m")
    age = _numeric_column(df, "age")
    mv = _numeric_column(df, "mv_season_end_eur")
    sliding = _numeric_column(df, "Sliding tackles per 90")
    long_passes = _numeric_column(df, "Long passes per 90")
    long_acc = _numeric_column(df, "Accurate long passes, %")
    minutes = _numeric_column(df, "minutes")
    interceptions = _numeric_column(df, "Interceptions per 90")

    # 1. Defensive actions z-score within tier
    if def_actions is not None and tier is not None:
        out["def_actions_z_within_tier"] = _group_zscore(def_actions, tier)
    else:
        out["def_actions_z_within_tier"] = _missing_feature(df.index)

    # 2. Pass length z-score within tier
    if pass_len is not None and tier is not None:
        out["pass_length_z_within_tier"] = _group_zscore(pass_len, tier)
    else:
        out["pass_length_z_within_tier"] = _missing_feature(df.index)

    # 3. Age z-score within tier
    if age is not None and tier is not None:
        out["age_z_within_tier"] = _group_zscore(age, tier)
    else:
        out["age_z_within_tier"] = _missing_feature(df.index)

    # 4. Log valuation relative to club_tier peers
    if mv is not None and club_tier is not None:
        positive = mv.where(mv > 0)
        log_mv = np.log(positive)
        peer_mean = log_mv.groupby(club_tier).transform("mean")
        out["log_valuation_vs_club_tier_peers"] = log_mv - peer_mean
    else:
        out["log_valuation_vs_club_tier_peers"] = _missing_feature(df.index)

    # 5. Sliding tackle share of defensive actions
    if sliding is not None and def_actions is not None:
        denom_ok = def_actions > 0
        share = sliding / def_actions.where(denom_ok)
        out["sliding_tackle_share_of_defensive_actions"] = share
    else:
        out["sliding_tackle_share_of_defensive_actions"] = _missing_feature(df.index)

    # 6. Successful long passes per 90
    if long_passes is not None and long_acc is not None:
        out["successful_long_passes_per_90"] = long_passes * long_acc / 100.0
    else:
        out["successful_long_passes_per_90"] = _missing_feature(df.index)

    # 7. Minutes z-score within tier
    if minutes is not None and tier is not None:
        out["minutes_z_within_tier"] = _group_zscore(minutes, tier)
    else:
        out["minutes_z_within_tier"] = _missing_feature(df.index)

    # 8. High interception outlier tag (above within-tier 95th percentile)
    if interceptions is not None and tier is not None:
        p95 = interceptions.groupby(tier).transform(lambda s: s.quantile(0.95))
        flag = (interceptions > p95).astype("float64")
        flag = flag.where(interceptions.notna() & p95.notna())
        out["high_interception_outlier_tag"] = flag
    else:
        out["high_interception_outlier_tag"] = _missing_feature(df.index)

    return out