def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: '{col}'")
    return pd.to_numeric(df[col], errors="coerce")


def _safe_div(num, den, mask=None):
    den = den.where(den != 0)
    out = num / den
    if mask is not None:
        out = out.where(mask)
    return out.astype(float)


def derive_features(df):
    required = [
        "mv_season_start_eur", "mv_season_end_eur",
        "Dribbles per 90", "Successful dribbles, %",
        "Long passes per 90", "Passes per 90",
        "Crosses from left flank per 90", "Crosses from right flank per 90",
        "Head goals per 90", "Goals per 90",
        "Smart passes per 90", "Accurate smart passes, %",
        "Duels per 90", "Duels won, %",
        "Fouls per 90", "Fouls suffered per 90",
    ]
    for col in required:
        if col not in df.columns:
            raise KeyError(f"Required base column missing: '{col}'")

    out = pd.DataFrame(index=df.index)

    # log_valuation_momentum_season
    mv_start = _safe_col(df, "mv_season_start_eur")
    mv_end = _safe_col(df, "mv_season_end_eur")
    valid_mv = (mv_start > 0) & (mv_end > 0)
    ratio = (mv_end / mv_start.where(mv_start > 0)).where(valid_mv)
    out["log_valuation_momentum_season"] = np.log(ratio.where(ratio > 0)).astype(float)

    # successful_dribbles_per_90
    dribbles = _safe_col(df, "Dribbles per 90")
    dribble_success = _safe_col(df, "Successful dribbles, %")
    out["successful_dribbles_per_90"] = (dribbles * dribble_success / 100.0).astype(float)

    # long_pass_share_of_passing
    long_passes = _safe_col(df, "Long passes per 90")
    passes = _safe_col(df, "Passes per 90")
    out["long_pass_share_of_passing"] = _safe_div(long_passes, passes, passes > 0)

    # flank_crossing_asymmetry
    left = _safe_col(df, "Crosses from left flank per 90")
    right = _safe_col(df, "Crosses from right flank per 90")
    cross_sum = left + right
    out["flank_crossing_asymmetry"] = _safe_div(
        (left - right).abs(), cross_sum, cross_sum > 0
    )

    # header_share_of_goals
    head_goals = _safe_col(df, "Head goals per 90")
    goals = _safe_col(df, "Goals per 90")
    out["header_share_of_goals"] = _safe_div(head_goals, goals, goals > 0)

    # successful_smart_passes_per_90
    smart_passes = _safe_col(df, "Smart passes per 90")
    smart_acc = _safe_col(df, "Accurate smart passes, %")
    out["successful_smart_passes_per_90"] = (smart_passes * smart_acc / 100.0).astype(float)

    # duels_won_per_90
    duels = _safe_col(df, "Duels per 90")
    duels_won_pct = _safe_col(df, "Duels won, %")
    out["duels_won_per_90"] = (duels * duels_won_pct / 100.0).astype(float)

    # fouls_committed_share
    fouls = _safe_col(df, "Fouls per 90")
    fouls_suffered = _safe_col(df, "Fouls suffered per 90")
    foul_sum = fouls + fouls_suffered
    out["fouls_committed_share"] = _safe_div(fouls, foul_sum, foul_sum > 0)

    return out