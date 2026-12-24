def _get_numeric_column(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator, valid_mask=None):
    denom = denominator.where(denominator > 0)
    if valid_mask is not None:
        denom = denom.where(valid_mask)
    return numerator / denom


def _xa_pct_rank_within_tier(df):
    if "xA per 90" not in df.columns or "tier" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    xa = pd.to_numeric(df["xA per 90"], errors="coerce")
    tier = df["tier"]
    ranked = xa.groupby(tier).rank(pct=True)
    return ranked.reindex(df.index)


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # Percentile rank of xA per 90 within each tier group
    out["xA_pct_rank_within_tier"] = _xa_pct_rank_within_tier(df)

    # Share of passing volume that is long
    long_passes = _get_numeric_column(df, "Long passes per 90")
    passes = _get_numeric_column(df, "Passes per 90")
    out["direct_play_share"] = _safe_ratio(long_passes, passes)

    # Fraction of goals scored with the head
    head_goals = _get_numeric_column(df, "Head goals per 90")
    goals = _get_numeric_column(df, "Goals per 90")
    out["headed_goal_share"] = _safe_ratio(head_goals, goals)

    # Playing time per available day
    minutes = _get_numeric_column(df, "minutes")
    inj_days = _get_numeric_column(df, "inj_days_out")
    available_days = 365 - inj_days
    out["minutes_per_available_day"] = _safe_ratio(minutes, available_days)

    # Shot assists per pass into the penalty area
    shot_assists = _get_numeric_column(df, "Shot assists per 90")
    penalty_area_passes = _get_numeric_column(df, "Passes to penalty area per 90")
    out["shot_assist_per_penalty_area_pass"] = _safe_ratio(
        shot_assists, penalty_area_passes
    )

    # Successful dribbles per 90 (volume-times-success composite)
    dribbles = _get_numeric_column(df, "Dribbles per 90")
    dribble_success_pct = _get_numeric_column(df, "Successful dribbles, %")
    out["dribble_success_volume"] = dribbles * dribble_success_pct / 100

    # Share of foul involvement that is fouls won
    fouls_suffered = _get_numeric_column(df, "Fouls suffered per 90")
    fouls_committed = _get_numeric_column(df, "Fouls per 90")
    total_fouls = fouls_suffered + fouls_committed
    out["fouls_drawn_share"] = _safe_ratio(fouls_suffered, total_fouls)

    return out