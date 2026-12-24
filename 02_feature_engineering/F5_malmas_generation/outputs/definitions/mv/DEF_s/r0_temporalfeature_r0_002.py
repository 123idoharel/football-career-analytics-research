def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_ratio(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _feat_log_momentum(df):
    if not _has_cols(df, ["mv_season_end_eur", "mv_season_start_eur"]):
        return None
    end = _get_numeric(df, "mv_season_end_eur")
    start = _get_numeric(df, "mv_season_start_eur")
    ratio = end / start.where(start > 0)
    ratio = ratio.where(ratio > 0)
    return pd.Series(np.log(ratio.values), index=df.index, name="mv_season_log_momentum")


def _feat_tier_zscore(df):
    if not _has_cols(df, ["PAdj Interceptions", "tier"]):
        return None
    x = _get_numeric(df, "PAdj Interceptions")
    grp = x.groupby(df["tier"])
    mean = grp.transform("mean")
    std = grp.transform("std")
    std = std.where(std != 0)
    z = (x - mean) / std
    return z.rename("padj_interceptions_tier_zscore")


def _feat_xa_per_key_pass(df):
    if not _has_cols(df, ["Key passes per 90", "xA per 90"]):
        return None
    xa = _get_numeric(df, "xA per 90")
    kp = _get_numeric(df, "Key passes per 90")
    return _safe_ratio(xa, kp).rename("xa_per_key_pass")


def _feat_minutes_per_appearance(df):
    if not _has_cols(df, ["minutes", "matches"]):
        return None
    mins = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    return _safe_ratio(mins, matches).rename("minutes_per_appearance")


def _feat_availability_ratio(df):
    if "inj_days_out" not in df.columns:
        return None
    inj = _get_numeric(df, "inj_days_out")
    return (1 - np.clip(inj / 365, 0, 1)).rename("season_availability_ratio")


def _feat_progressive_pass_share(df):
    if not _has_cols(df, ["Progressive passes per 90", "Passes per 90"]):
        return None
    prog = _get_numeric(df, "Progressive passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    return _safe_ratio(prog, passes).rename("progressive_pass_share")


def _feat_defensive_duels_won_per_90(df):
    if not _has_cols(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        return None
    vol = _get_numeric(df, "Defensive duels per 90")
    pct = _get_numeric(df, "Defensive duels won, %")
    return (vol * pct / 100).rename("defensive_duels_won_per_90")


def _feat_offensive_duel_role_share(df):
    if not _has_cols(df, ["Offensive duels per 90", "Duels per 90"]):
        return None
    off = _get_numeric(df, "Offensive duels per 90")
    tot = _get_numeric(df, "Duels per 90")
    return _safe_ratio(off, tot).rename("offensive_duel_role_share")


def _feat_fouls_per_defensive_duel(df):
    if not _has_cols(df, ["Fouls per 90", "Defensive duels per 90"]):
        return None
    fouls = _get_numeric(df, "Fouls per 90")
    duels = _get_numeric(df, "Defensive duels per 90")
    return _safe_ratio(fouls, duels).rename("fouls_per_defensive_duel")


def _feat_aerial_duels_won_per_90(df):
    if not _has_cols(df, ["Aerial duels per 90", "Aerial duels won, %"]):
        return None
    vol = _get_numeric(df, "Aerial duels per 90")
    pct = _get_numeric(df, "Aerial duels won, %")
    return (vol * pct / 100).rename("aerial_duels_won_per_90")


def derive_features(df):
    builders = [
        _feat_log_momentum,
        _feat_tier_zscore,
        _feat_xa_per_key_pass,
        _feat_minutes_per_appearance,
        _feat_availability_ratio,
        _feat_progressive_pass_share,
        _feat_defensive_duels_won_per_90,
        _feat_offensive_duel_role_share,
        _feat_fouls_per_defensive_duel,
        _feat_aerial_duels_won_per_90,
    ]
    out = {}
    for build in builders:
        s = build(df)
        if s is not None:
            out[s.name] = s.reindex(df.index)
    return pd.DataFrame(out, index=df.index)