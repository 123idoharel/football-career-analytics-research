BASE_COLUMNS = {
    "log_mv_end_z_within_tier_club_tier": ["mv_end_eur", "tier", "club_tier"],
    "successful_progressive_passes_per90": ["Progressive passes per 90", "Accurate progressive passes, %"],
    "creation_share_of_expected_output": ["xA per 90", "xG per 90"],
    "successful_crosses_per90": ["Crosses per 90", "Accurate crosses, %"],
    "long_ball_target_share": ["Received long passes per 90", "Received passes per 90"],
    "progressive_run_per_dribble": ["Progressive runs per 90", "Dribbles per 90"],
    "injury_days_per_1000_minutes": ["inj_days_out", "minutes"],
    "fouls_drawn_to_committed_ratio": ["Fouls suffered per 90", "Fouls per 90"],
}


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _log_mv_end_z_within_tier_club_tier(df):
    if not _has_columns(df, BASE_COLUMNS["log_mv_end_z_within_tier_club_tier"]):
        return _nan_series(df.index)

    mv = _numeric(df, "mv_end_eur")
    lg = np.log(mv.where(mv > 0))
    keys = [df["tier"].astype("object"), df["club_tier"].astype("object")]
    grp = lg.groupby(keys, dropna=False)
    mean = grp.transform("mean")
    sd = grp.transform("std")
    valid_sd = sd.where(sd > 0)
    z = (lg - mean) / valid_sd
    return z.astype("float64")


def _successful_progressive_passes_per90(df):
    if not _has_columns(df, BASE_COLUMNS["successful_progressive_passes_per90"]):
        return _nan_series(df.index)
    a = _numeric(df, "Progressive passes per 90")
    b = _numeric(df, "Accurate progressive passes, %")
    return a * b / 100


def _creation_share_of_expected_output(df):
    if not _has_columns(df, BASE_COLUMNS["creation_share_of_expected_output"]):
        return _nan_series(df.index)
    xa = _numeric(df, "xA per 90")
    xg = _numeric(df, "xG per 90")
    total = xa + xg
    return _safe_ratio(xa, total)


def _successful_crosses_per90(df):
    if not _has_columns(df, BASE_COLUMNS["successful_crosses_per90"]):
        return _nan_series(df.index)
    a = _numeric(df, "Crosses per 90")
    b = _numeric(df, "Accurate crosses, %")
    return a * b / 100


def _long_ball_target_share(df):
    if not _has_columns(df, BASE_COLUMNS["long_ball_target_share"]):
        return _nan_series(df.index)
    num = _numeric(df, "Received long passes per 90")
    den = _numeric(df, "Received passes per 90")
    return _safe_ratio(num, den)


def _progressive_run_per_dribble(df):
    if not _has_columns(df, BASE_COLUMNS["progressive_run_per_dribble"]):
        return _nan_series(df.index)
    num = _numeric(df, "Progressive runs per 90")
    den = _numeric(df, "Dribbles per 90")
    return _safe_ratio(num, den)


def _injury_days_per_1000_minutes(df):
    if not _has_columns(df, BASE_COLUMNS["injury_days_per_1000_minutes"]):
        return _nan_series(df.index)
    inj = _numeric(df, "inj_days_out")
    mins = _numeric(df, "minutes")
    return _safe_ratio(inj, mins) * 1000


def _fouls_drawn_to_committed_ratio(df):
    if not _has_columns(df, BASE_COLUMNS["fouls_drawn_to_committed_ratio"]):
        return _nan_series(df.index)
    drawn = _numeric(df, "Fouls suffered per 90")
    committed = _numeric(df, "Fouls per 90")
    return _safe_ratio(drawn, committed)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["log_mv_end_z_within_tier_club_tier"] = _log_mv_end_z_within_tier_club_tier(df)
    out["successful_progressive_passes_per90"] = _successful_progressive_passes_per90(df)
    out["creation_share_of_expected_output"] = _creation_share_of_expected_output(df)
    out["successful_crosses_per90"] = _successful_crosses_per90(df)
    out["long_ball_target_share"] = _long_ball_target_share(df)
    out["progressive_run_per_dribble"] = _progressive_run_per_dribble(df)
    out["injury_days_per_1000_minutes"] = _injury_days_per_1000_minutes(df)
    out["fouls_drawn_to_committed_ratio"] = _fouls_drawn_to_committed_ratio(df)
    return out