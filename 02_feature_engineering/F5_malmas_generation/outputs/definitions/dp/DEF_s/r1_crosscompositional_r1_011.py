def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numerator, denominator, positive_only=False):
    if positive_only:
        safe_den = denominator.where(denominator > 0)
    else:
        safe_den = denominator.where(denominator != 0)
    return numerator / safe_den


def _duel_win_profile_gap(df):
    cols = ["Defensive duels won, %", "Offensive duels won, %"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    d = _numeric_series(df, cols[0])
    o = _numeric_series(df, cols[1])
    return d - o


def _defensive_volume_under_tier_step(df):
    cols = ["Successful defensive actions per 90", "tier_d", "tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    s = _numeric_series(df, cols[0])
    td = _numeric_series(df, cols[1])
    t = _numeric_series(df, cols[2])
    return s * (td - t)


def _progressive_pass_share(df):
    cols = ["Progressive passes per 90", "Passes per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    prog = _numeric_series(df, cols[0])
    passes = _numeric_series(df, cols[1])
    return _safe_divide(prog, passes, positive_only=True)


def _sliding_tackle_commitment_share(df):
    cols = ["Sliding tackles per 90", "Defensive duels per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    slides = _numeric_series(df, cols[0])
    duels = _numeric_series(df, cols[1])
    return _safe_divide(slides, duels, positive_only=True)


def _progression_by_carry_share(df):
    cols = ["Progressive runs per 90", "Progressive passes per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    runs = _numeric_series(df, cols[0])
    passes = _numeric_series(df, cols[1])
    return _safe_divide(runs, runs + passes, positive_only=True)


def _playing_time_availability_ratio(df):
    cols = ["minutes", "inj_days_out"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    minutes = _numeric_series(df, cols[0])
    injury = _numeric_series(df, cols[1])
    return _safe_divide(minutes, minutes + injury, positive_only=True)


def _club_standing_step_on_move(df):
    cols = ["club_tier_d", "club_tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    dest = _numeric_series(df, cols[0])
    origin = _numeric_series(df, cols[1])
    return dest - origin


def _progressive_precision_gap(df):
    cols = ["Accurate progressive passes, %", "Accurate passes, %"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    prog = _numeric_series(df, cols[0])
    allp = _numeric_series(df, cols[1])
    return prog - allp


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["duel_win_profile_gap"] = _duel_win_profile_gap(df)
    out["defensive_volume_under_tier_step"] = _defensive_volume_under_tier_step(df)
    out["progressive_pass_share"] = _progressive_pass_share(df)
    out["sliding_tackle_commitment_share"] = _sliding_tackle_commitment_share(df)
    out["progression_by_carry_share"] = _progression_by_carry_share(df)
    out["playing_time_availability_ratio"] = _playing_time_availability_ratio(df)
    out["club_standing_step_on_move"] = _club_standing_step_on_move(df)
    out["progressive_precision_gap"] = _progressive_precision_gap(df)
    return out