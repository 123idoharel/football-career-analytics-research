def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _log_mv_end_z_within_tier_club_tier(df):
    cols = ["mv_end_eur", "tier", "club_tier"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")

    mv = _get_numeric(df, "mv_end_eur")
    lg = np.log(mv.where(mv > 0))
    keys = [df["tier"], df["club_tier"]]
    grp = lg.groupby(keys)
    sd = grp.transform("std")
    mean = grp.transform("mean")
    sd_safe = sd.where(sd > 0)
    z = (lg - mean) / sd_safe
    return z.where(sd > 0)


def _successful_progressive_passes_per90(df):
    cols = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    a = _get_numeric(df, "Progressive passes per 90")
    b = _get_numeric(df, "Accurate progressive passes, %")
    return a * b / 100


def _creation_share_of_expected_output(df):
    cols = ["xA per 90", "xG per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    xa = _get_numeric(df, "xA per 90")
    xg = _get_numeric(df, "xG per 90")
    total = xa + xg
    return _safe_ratio(xa, total)


def _successful_crosses_per90(df):
    cols = ["Crosses per 90", "Accurate crosses, %"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    a = _get_numeric(df, "Crosses per 90")
    b = _get_numeric(df, "Accurate crosses, %")
    return a * b / 100


def _long_ball_target_share(df):
    cols = ["Received long passes per 90", "Received passes per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    num = _get_numeric(df, "Received long passes per 90")
    den = _get_numeric(df, "Received passes per 90")
    return _safe_ratio(num, den)


def _progressive_run_per_dribble(df):
    cols = ["Progressive runs per 90", "Dribbles per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    num = _get_numeric(df, "Progressive runs per 90")
    den = _get_numeric(df, "Dribbles per 90")
    return _safe_ratio(num, den)


def _injury_days_per_1000_minutes(df):
    cols = ["inj_days_out", "minutes"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    inj = _get_numeric(df, "inj_days_out")
    mins = _get_numeric(df, "minutes")
    return _safe_ratio(inj, mins) * 1000


def _fouls_drawn_to_committed_ratio(df):
    cols = ["Fouls suffered per 90", "Fouls per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    drawn = _get_numeric(df, "Fouls suffered per 90")
    committed = _get_numeric(df, "Fouls per 90")
    return _safe_ratio(drawn, committed)


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result["log_mv_end_z_within_tier_club_tier"] = _log_mv_end_z_within_tier_club_tier(df)
    result["successful_progressive_passes_per90"] = _successful_progressive_passes_per90(df)
    result["creation_share_of_expected_output"] = _creation_share_of_expected_output(df)
    result["successful_crosses_per90"] = _successful_crosses_per90(df)
    result["long_ball_target_share"] = _long_ball_target_share(df)
    result["progressive_run_per_dribble"] = _progressive_run_per_dribble(df)
    result["injury_days_per_1000_minutes"] = _injury_days_per_1000_minutes(df)
    result["fouls_drawn_to_committed_ratio"] = _fouls_drawn_to_committed_ratio(df)
    return result