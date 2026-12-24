def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _rank_within_group(df, group_col, value_col):
    if group_col not in df.columns or value_col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    values = _numeric_series(df, value_col)
    groups = df[group_col]
    return values.groupby(groups).rank(pct=True).astype("float64")


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    shots_against_p90 = _numeric_series(df, "Shots against per 90")
    save_rate = _numeric_series(df, "Save rate, %")
    out["saves_per_90"] = shots_against_p90 * save_rate / 100

    conceded_p90 = _numeric_series(df, "Conceded goals per 90")
    xg_against_p90 = _numeric_series(df, "xG against per 90")
    out["goals_conceded_above_xg_per_90"] = conceded_p90 - xg_against_p90

    out["clean_sheet_rate_pct_rank_within_tier"] = _rank_within_group(
        df, "tier", "clean_sheet_rate"
    )

    minutes = _numeric_series(df, "minutes")
    matches = _numeric_series(df, "matches")
    out["minutes_per_appearance"] = _safe_divide(minutes, matches)

    exits_p90 = _numeric_series(df, "Exits per 90")
    out["exits_per_shot_against"] = _safe_divide(exits_p90, shots_against_p90)

    out["passes_per_90_pct_rank_within_club_tier"] = _rank_within_group(
        df, "club_tier", "Passes per 90"
    )

    out["defensive_actions_pct_rank_within_tier"] = _rank_within_group(
        df, "tier", "Successful defensive actions per 90"
    )

    inj_days_out = _numeric_series(df, "inj_days_out")
    out["injury_days_per_appearance"] = _safe_divide(inj_days_out, matches)

    return out