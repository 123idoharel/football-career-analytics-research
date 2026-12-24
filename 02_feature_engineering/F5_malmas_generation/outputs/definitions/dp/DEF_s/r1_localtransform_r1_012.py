def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    valid_denominator = denominator.where(denominator > 0)
    return numerator / valid_denominator


def _log1p_safe(values):
    valid_values = values.where(values > -1)
    return pd.Series(np.log1p(valid_values.to_numpy()), index=values.index, dtype="float64")


def derive_features(df):
    succ_att = _get_numeric(df, "Successful attacking actions per 90")
    succ_def = _get_numeric(df, "Successful defensive actions per 90")
    prog_passes = _get_numeric(df, "Progressive passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    fouls = _get_numeric(df, "Fouls per 90")
    def_duels = _get_numeric(df, "Defensive duels per 90")
    prog_runs = _get_numeric(df, "Progressive runs per 90")
    sliding_tackles = _get_numeric(df, "Sliding tackles per 90")
    aerial_duels = _get_numeric(df, "Aerial duels per 90")
    aerial_pct = _get_numeric(df, "Aerial duels won, %")
    long_passes = _get_numeric(df, "Long passes per 90")
    crosses_left = _get_numeric(df, "Crosses from left flank per 90")
    crosses_right = _get_numeric(df, "Crosses from right flank per 90")

    result = pd.DataFrame(index=df.index)

    two_way_total = succ_att + succ_def
    result["two_way_attacking_share"] = _safe_divide(succ_att, two_way_total)

    result["progressive_pass_share"] = _safe_divide(prog_passes, passes)

    result["fouls_per_defensive_duel"] = _safe_divide(fouls, def_duels)

    result["log1p_progressive_runs_per_90"] = _log1p_safe(prog_runs)

    result["ground_tackle_commitment_ratio"] = _safe_divide(sliding_tackles, def_duels)

    result["aerial_duels_won_per_90"] = aerial_duels * aerial_pct / 100.0

    result["long_pass_share"] = _safe_divide(long_passes, passes)

    flank_diff = crosses_left - crosses_right
    flank_total = crosses_left + crosses_right
    result["lateral_crossing_bias"] = _safe_divide(flank_diff, flank_total)

    return result