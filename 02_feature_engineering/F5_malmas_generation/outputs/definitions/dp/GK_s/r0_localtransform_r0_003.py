def _get_numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(numerator, denominator):
    denom_safe = denominator.where(denominator > 0)
    return numerator / denom_safe


def _group_pct_rank(values, groups):
    result = pd.Series(np.nan, index=values.index, dtype="float64")
    if values.isna().all() or groups.isna().all():
        return result
    ranked = values.groupby(groups).rank(pct=True)
    result = ranked.astype("float64")
    result[groups.isna()] = np.nan
    return result


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    xg_against = _get_numeric_column(df, "xG against per 90")
    shots_against = _get_numeric_column(df, "Shots against per 90")
    out["xg_against_per_shot_faced"] = _safe_ratio(xg_against, shots_against)

    save_rate = _get_numeric_column(df, "Save rate, %")
    tier = _get_numeric_column(df, "tier")
    out["save_rate_pct_rank_within_tier"] = _group_pct_rank(save_rate, tier)

    tier_d = _get_numeric_column(df, "tier_d")
    out["tier_move_direction"] = tier_d - tier

    club_tier = _get_numeric_column(df, "club_tier")
    club_tier_d = _get_numeric_column(df, "club_tier_d")
    out["club_tier_move"] = club_tier_d - club_tier

    long_passes = _get_numeric_column(df, "Long passes per 90")
    passes = _get_numeric_column(df, "Passes per 90")
    out["long_pass_share_of_total"] = _safe_ratio(long_passes, passes)

    minutes = _get_numeric_column(df, "minutes")
    matches = _get_numeric_column(df, "matches")
    out["minutes_per_appearance"] = _safe_ratio(minutes, matches)

    inj_max_days = _get_numeric_column(df, "inj_max_days")
    flag = (inj_max_days >= 28).astype("float64")
    flag[inj_max_days.isna()] = np.nan
    out["long_term_injury_flag"] = flag

    mv_pre = _get_numeric_column(df, "mv_pre_transfer_eur")
    mv_start = _get_numeric_column(df, "mv_season_start_eur")
    valid = (mv_pre > 0) & (mv_start > 0)
    ratio = (mv_pre.where(valid)) / (mv_start.where(valid))
    out["log_valuation_change_in_season"] = np.log(ratio)

    exits = _get_numeric_column(df, "Exits per 90")
    out["exits_pct_rank_within_tier"] = _group_pct_rank(exits, tier)

    return out