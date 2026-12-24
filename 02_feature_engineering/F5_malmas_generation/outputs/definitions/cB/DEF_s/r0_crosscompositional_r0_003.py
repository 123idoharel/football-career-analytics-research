def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _group_key(df, col):
    if col in df.columns:
        return df[col]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _group_z(values, groups):
    values = values.astype(float)
    grouped = values.groupby(groups)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    valid = std.notna() & (std != 0)
    z = (values - mean) / std
    return z.where(valid)


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. def_duels_won_per_90_tier_z
    dd = _num(df, "Defensive duels per 90")
    ddw_pct = _num(df, "Defensive duels won, %")
    tier = _group_key(df, "tier")
    dw = dd * ddw_pct / 100.0
    out["def_duels_won_per_90_tier_z"] = _group_z(dw, tier)

    # 2. completed_progressive_passes_per_90
    pp = _num(df, "Progressive passes per 90")
    acc_prog = _num(df, "Accurate progressive passes, %")
    acc_pass = _num(df, "Accurate passes, %")
    out["completed_progressive_passes_per_90"] = pp * acc_prog / 100.0

    # 3. progressive_pass_accuracy_gap
    out["progressive_pass_accuracy_gap"] = acc_prog - acc_pass

    # 4. def_action_success_vs_club_level
    succ = _num(df, "Successful defensive actions per 90")
    inter = _num(df, "Interceptions per 90")
    club_tier = _group_key(df, "club_tier")
    denom = dd + inter
    ratio = (succ / denom).where(denom > 0)
    out["def_action_success_vs_club_level"] = _group_z(ratio, club_tier)

    # 5. successful_long_pass_share
    lp = _num(df, "Long passes per 90")
    acc_long = _num(df, "Accurate long passes, %")
    passes = _num(df, "Passes per 90")
    completed_long = lp * acc_long / 100.0
    out["successful_long_pass_share"] = (completed_long / passes).where(passes > 0)

    # 6. minutes_per_appearance_availability
    minutes = _num(df, "minutes")
    matches = _num(df, "matches")
    out["minutes_per_appearance_availability"] = (minutes / matches).where(matches > 0)

    # 7. market_value_log_growth
    mv_start = _num(df, "mv_start_eur")
    mv_end = _num(df, "mv_end_eur")
    valid_growth = mv_start.notna() & mv_end.notna() & (mv_start > 0) & (mv_end > 0)
    growth_ratio = (mv_end / mv_start).where(valid_growth)
    out["market_value_log_growth"] = np.log(growth_ratio)

    # 8. market_value_relative_to_club_tier
    log_start = np.log(mv_start.where(mv_start > 0))
    club_tier_mv = _group_key(df, "club_tier")
    group_mean_log = log_start.groupby(club_tier_mv).transform("mean")
    out["market_value_relative_to_club_tier"] = log_start - group_mean_log

    # 9. aerial_wins_per_90_height_adjusted
    ad = _num(df, "Aerial duels per 90")
    aw_pct = _num(df, "Aerial duels won, %")
    height = _num(df, "height")
    aerial_won = ad * aw_pct / 100.0
    out["aerial_wins_per_90_height_adjusted"] = (aerial_won / (height / 180.0)).where(height > 0)

    return out