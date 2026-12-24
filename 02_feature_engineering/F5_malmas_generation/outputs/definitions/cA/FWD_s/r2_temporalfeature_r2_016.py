def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denominator_pos = denominator.where(denominator > 0)
    return numerator / denominator_pos


def _pre_assist_chain_share(df):
    cols = ["Second assists per 90", "Third assists per 90", "Assists per 90"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    assists = _numeric(df, "Assists per 90")
    second = _numeric(df, "Second assists per 90")
    third = _numeric(df, "Third assists per 90")
    den = assists + second + third
    return _safe_divide(second + third, den)


def _xa_per_key_pass(df):
    cols = ["xA per 90", "Key passes per 90"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    xa = _numeric(df, "xA per 90")
    kp = _numeric(df, "Key passes per 90")
    return _safe_divide(xa, kp)


def _log_mv_end_zscore_within_club_tier(df):
    cols = ["mv_end_eur", "club_tier"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    mv = _numeric(df, "mv_end_eur")
    tier = df["club_tier"]
    lv = np.log(mv.where(mv > 0))
    grouped = lv.groupby(tier)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    z = (lv - group_mean) / group_std.where(group_std > 0)
    return z


def _completed_progressive_passes_per_90(df):
    cols = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    prog = _numeric(df, "Progressive passes per 90")
    acc = _numeric(df, "Accurate progressive passes, %")
    return prog * acc / 100


def _receiving_involvement_share(df):
    cols = ["Received passes per 90", "Passes per 90"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    received = _numeric(df, "Received passes per 90")
    passes = _numeric(df, "Passes per 90")
    return _safe_divide(received, passes)


def _completed_crosses_per_90(df):
    cols = ["Crosses per 90", "Accurate crosses, %"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    crosses = _numeric(df, "Crosses per 90")
    acc = _numeric(df, "Accurate crosses, %")
    return crosses * acc / 100


def _fouls_per_defensive_duel(df):
    cols = ["Fouls per 90", "Defensive duels per 90"]
    if not _columns_present(df, cols):
        return _nan_series(df)
    fouls = _numeric(df, "Fouls per 90")
    duels = _numeric(df, "Defensive duels per 90")
    return _safe_divide(fouls, duels)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["pre_assist_chain_share"] = _pre_assist_chain_share(df)
    out["xa_per_key_pass"] = _xa_per_key_pass(df)
    out["log_mv_end_zscore_within_club_tier"] = _log_mv_end_zscore_within_club_tier(df)
    out["completed_progressive_passes_per_90"] = _completed_progressive_passes_per_90(df)
    out["receiving_involvement_share"] = _receiving_involvement_share(df)
    out["completed_crosses_per_90"] = _completed_crosses_per_90(df)
    out["fouls_per_defensive_duel"] = _fouls_per_defensive_duel(df)
    return out