def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(numerator, denominator):
    valid = denominator.notna() & numerator.notna() & (denominator > 0)
    out = pd.Series(np.nan, index=numerator.index, dtype="float64")
    out.loc[valid] = numerator.loc[valid] / denominator.loc[valid]
    return out


def _group_pct_rank(values, groups):
    out = pd.Series(np.nan, index=values.index, dtype="float64")
    valid = values.notna() & groups.notna()
    if valid.any():
        ranked = values.loc[valid].groupby(groups.loc[valid]).rank(pct=True)
        out.loc[valid] = ranked.astype("float64")
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. prevented_goals_pct_rank_in_tier
    prevented = _numeric_column(df, "Prevented goals per 90")
    if "tier" in df.columns:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index, dtype="object")
    out["prevented_goals_pct_rank_in_tier"] = _group_pct_rank(prevented, tier)

    # 2. save_rate_pct_rank_in_club_tier
    save_rate = _numeric_column(df, "Save rate, %")
    if "club_tier" in df.columns:
        club_tier = df["club_tier"]
    else:
        club_tier = pd.Series(np.nan, index=df.index, dtype="object")
    out["save_rate_pct_rank_in_club_tier"] = _group_pct_rank(save_rate, club_tier)

    # 3. long_ball_share_of_distribution
    long_passes = _numeric_column(df, "Long passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    out["long_ball_share_of_distribution"] = _safe_ratio(long_passes, passes)

    # 4. log_market_value_momentum
    mv_start = _numeric_column(df, "mv_start_eur")
    mv_end = _numeric_column(df, "mv_end_eur")
    momentum = pd.Series(np.nan, index=df.index, dtype="float64")
    both_pos = mv_start.notna() & mv_end.notna() & (mv_start > 0) & (mv_end > 0)
    momentum.loc[both_pos] = (
        np.log(mv_end.loc[both_pos]) - np.log(mv_start.loc[both_pos])
    )
    out["log_market_value_momentum"] = momentum

    # 5. minutes_per_appearance_share
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    out["minutes_per_appearance_share"] = _safe_ratio(minutes, matches * 90)

    # 6. log_injury_days_out
    inj_days = _numeric_column(df, "inj_days_out")
    log_inj = pd.Series(np.nan, index=df.index, dtype="float64")
    nonneg = inj_days.notna() & (inj_days >= 0)
    log_inj.loc[nonneg] = np.log1p(inj_days.loc[nonneg])
    out["log_injury_days_out"] = log_inj

    # 7. exits_per_shot_faced
    exits = _numeric_column(df, "Exits per 90")
    shots_against = _numeric_column(df, "Shots against per 90")
    out["exits_per_shot_faced"] = _safe_ratio(exits, shots_against)

    # 8. age_offset_from_gk_peak
    age = _numeric_column(df, "age")
    out["age_offset_from_gk_peak"] = (age - 29) ** 2

    return out