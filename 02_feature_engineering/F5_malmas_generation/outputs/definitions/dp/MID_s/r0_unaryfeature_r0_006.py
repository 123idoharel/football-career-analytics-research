def _get_numeric_column(df, col):
    if df is None or col not in df.columns:
        return pd.Series(np.nan, index=df.index if df is not None else None, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _binary_flag(series, true_mask, false_mask):
    out = pd.Series(np.nan, index=series.index, dtype=float)
    out[true_mask] = 1.0
    out[false_mask] = 0.0
    return out


def _band(series, bins, labels):
    return pd.cut(series, bins=bins, labels=labels, right=True, include_lowest=True).astype("category")


def build_derived_features(df):
    index = df.index
    result = pd.DataFrame(index=index)

    # log10_mv_season_start
    mv = _get_numeric_column(df, "mv_season_start_eur")
    positive = mv > 0
    log_vals = pd.Series(np.nan, index=index, dtype=float)
    log_vals[positive] = np.log10(mv[positive])
    result["log10_mv_season_start"] = log_vals

    # age_career_stage
    age = _get_numeric_column(df, "age")
    result["age_career_stage"] = _band(
        age,
        bins=[-np.inf, 21, 25, 29, np.inf],
        labels=["youth", "developing", "peak", "veteran"],
    )

    # is_top_quartile_club
    tier = _get_numeric_column(df, "club_tier")
    result["is_top_quartile_club"] = pd.Series(np.nan, index=index, dtype=float)
    result.loc[tier == 1, "is_top_quartile_club"] = 1.0
    result.loc[tier.isin([2, 3, 4]), "is_top_quartile_club"] = 0.0

    # log1p_injury_days_out
    inj = _get_numeric_column(df, "inj_days_out")
    non_negative = inj >= 0
    log1p_vals = pd.Series(np.nan, index=index, dtype=float)
    log1p_vals[non_negative] = np.log1p(inj[non_negative])
    result["log1p_injury_days_out"] = log1p_vals

    # limited_sample_flag
    minutes = _get_numeric_column(df, "minutes")
    result["limited_sample_flag"] = _binary_flag(
        minutes, true_mask=minutes < 900, false_mask=minutes >= 900
    )

    # scored_in_season_flag
    goals = _get_numeric_column(df, "Goals per 90")
    result["scored_in_season_flag"] = _binary_flag(
        goals, true_mask=goals > 0, false_mask=goals == 0
    )

    # dribbler_role
    dribbles = _get_numeric_column(df, "Dribbles per 90")
    result["dribbler_role"] = _band(
        dribbles,
        bins=[-np.inf, 0, 1.5, 4, np.inf],
        labels=["none", "occasional", "regular", "primary"],
    )

    # passing_directness_band
    pass_len = _get_numeric_column(df, "Average pass length, m")
    result["passing_directness_band"] = _band(
        pass_len,
        bins=[-np.inf, 17, 22, np.inf],
        labels=["short", "medium", "direct"],
    )

    # aerial_scoring_flag
    head_goals = _get_numeric_column(df, "Head goals per 90")
    result["aerial_scoring_flag"] = _binary_flag(
        head_goals, true_mask=head_goals > 0, false_mask=head_goals == 0
    )

    # booked_in_season_flag
    yellow = _get_numeric_column(df, "Yellow cards per 90")
    result["booked_in_season_flag"] = _binary_flag(
        yellow, true_mask=yellow > 0, false_mask=yellow == 0
    )

    return result