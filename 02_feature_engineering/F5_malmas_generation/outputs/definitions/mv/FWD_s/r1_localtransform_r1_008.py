def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _assists_minus_xa_per_90(df):
    cols = ["Assists per 90", "xA per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="assists_minus_xa_per_90")
    a = _numeric_series(df, "Assists per 90")
    x = _numeric_series(df, "xA per 90")
    return (a - x).rename("assists_minus_xa_per_90")


def _completed_passes_to_box_per90(df):
    cols = ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="completed_passes_to_box_per90")
    p = _numeric_series(df, "Passes to penalty area per 90")
    acc = _numeric_series(df, "Accurate passes to penalty area, %")
    return (p * (acc / 100.0)).rename("completed_passes_to_box_per90")


def _shots_on_target_per90(df):
    cols = ["Shots per 90", "Shots on target, %"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="shots_on_target_per90")
    s = _numeric_series(df, "Shots per 90")
    sot = _numeric_series(df, "Shots on target, %")
    return (s * (sot / 100.0)).rename("shots_on_target_per90")


def _aerial_duel_share(df):
    cols = ["Aerial duels per 90", "Duels per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="aerial_duel_share")
    aerial = _numeric_series(df, "Aerial duels per 90")
    duels = _numeric_series(df, "Duels per 90")
    return _safe_divide(aerial, duels).rename("aerial_duel_share")


def _xg_per90_pct_rank_within_tier(df):
    cols = ["xG per 90", "tier"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="xg_per90_pct_rank_within_tier")
    xg = _numeric_series(df, "xG per 90")
    tier = df["tier"]
    ranks = xg.groupby(tier).rank(pct=True, na_option="keep")
    return ranks.astype(float).rename("xg_per90_pct_rank_within_tier")


def _box_touches_per_shot(df):
    cols = ["Touches in box per 90", "Shots per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="box_touches_per_shot")
    touches = _numeric_series(df, "Touches in box per 90")
    shots = _numeric_series(df, "Shots per 90")
    return _safe_divide(touches, shots).rename("box_touches_per_shot")


def _recurrent_injury_flag(df):
    cols = ["inj_count"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="recurrent_injury_flag")
    inj = _numeric_series(df, "inj_count")
    flag = (inj >= 2).astype(float)
    flag = flag.where(inj.notna())
    return flag.rename("recurrent_injury_flag")


def _successful_dribbles_per90(df):
    cols = ["Successful dribbles, %", "Dribbles per 90"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="successful_dribbles_per90")
    succ = _numeric_series(df, "Successful dribbles, %")
    dribbles = _numeric_series(df, "Dribbles per 90")
    return (dribbles * (succ / 100.0)).rename("successful_dribbles_per90")


def derive_features(df):
    parts = [
        _assists_minus_xa_per_90(df),
        _completed_passes_to_box_per90(df),
        _shots_on_target_per90(df),
        _aerial_duel_share(df),
        _xg_per90_pct_rank_within_tier(df),
        _box_touches_per_shot(df),
        _recurrent_injury_flag(df),
        _successful_dribbles_per90(df),
    ]
    out = pd.concat(parts, axis=1)
    out.index = df.index
    return out