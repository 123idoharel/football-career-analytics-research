def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _group_z_score(df, group_col, value_col):
    values = _numeric(df, value_col)
    grouped = values.groupby(df[group_col])
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    group_count = grouped.transform("count")
    valid_std = group_std.where((group_count > 1) & (group_std != 0))
    return (values - group_mean) / valid_std


def _group_pct_rank(df, group_col, value_col):
    values = _numeric(df, value_col)
    return values.groupby(df[group_col]).rank(pct=True, na_option="keep")


def _valuation_momentum_ratio(df):
    start = _numeric(df, "mv_start_eur")
    end = _numeric(df, "mv_end_eur")
    valid_start = start.where(start > 0)
    ratio = end / valid_start
    return ratio.where(start.notna() & end.notna() & (start > 0))


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    if _has_columns(df, ["club_tier", "Defensive duels won, %"]):
        out["defensive_duel_win_z_within_club_tier"] = _group_z_score(
            df, "club_tier", "Defensive duels won, %"
        )

    if _has_columns(df, ["tier", "Progressive passes per 90"]):
        out["progressive_pass_pct_rank_within_tier"] = _group_pct_rank(
            df, "tier", "Progressive passes per 90"
        )

    if _has_columns(df, ["tier", "minutes"]):
        out["workload_pct_rank_within_tier"] = _group_pct_rank(
            df, "tier", "minutes"
        )

    if _has_columns(df, ["club_tier", "Successful defensive actions per 90"]):
        out["defensive_actions_z_within_club_tier"] = _group_z_score(
            df, "club_tier", "Successful defensive actions per 90"
        )

    if _has_columns(df, ["club_tier", "inj_days_out"]):
        out["injury_burden_z_within_club_tier"] = _group_z_score(
            df, "club_tier", "inj_days_out"
        )

    if _has_columns(df, ["club_tier", "Passes to final third per 90"]):
        out["final_third_entry_z_within_club_tier"] = _group_z_score(
            df, "club_tier", "Passes to final third per 90"
        )

    if _has_columns(df, ["tier", "Aerial duels won, %"]):
        out["aerial_win_pct_rank_within_tier"] = _group_pct_rank(
            df, "tier", "Aerial duels won, %"
        )

    if _has_columns(df, ["club_tier", "Accurate long passes, %"]):
        out["long_pass_accuracy_z_within_club_tier"] = _group_z_score(
            df, "club_tier", "Accurate long passes, %"
        )

    if _has_columns(df, ["mv_start_eur", "mv_end_eur"]):
        out["valuation_momentum_ratio"] = _valuation_momentum_ratio(df)

    return out