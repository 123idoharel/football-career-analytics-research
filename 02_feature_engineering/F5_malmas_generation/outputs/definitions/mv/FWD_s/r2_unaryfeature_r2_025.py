_ALIASES = {
    "touches_box": ["Touches in box per 90", "Touches in box/90", "Touches in penalty area per 90", "Touches in box"],
    "shots": ["Shots per 90", "Shots/90", "Shots"],
    "sot_pct": ["Shots on target, %", "Shots on target %", "Shots on target, pct", "SoT %"],
    "conv": ["Goal conversion, %", "Goal conversion %", "Goal conversion"],
    "prog_runs": ["Progressive runs per 90", "Progressive runs/90", "Progressive carries per 90"],
    "prog_passes": ["Progressive passes per 90", "Progressive passes/90"],
    "off_duels": ["Offensive duels per 90", "Offensive duels/90", "Off duels per 90"],
    "def_duels": ["Defensive duels per 90", "Defensive duels/90", "Def duels per 90"],
    "xg": ["xG per 90", "xG/90", "xG"],
    "mv": ["mv_season_end_eur", "market_value_season_end_eur"],
    "tier": ["tier"],
    "inj_days": ["inj_days_out"],
    "inj_cnt": ["inj_count"],
    "height": ["height"],
}


def _norm(name):
    return "".join(ch for ch in str(name).lower() if ch.isalnum())


def _resolve(df, key):
    norm_map = {}
    for c in df.columns:
        norm_map.setdefault(_norm(c), c)
    for cand in _ALIASES.get(key, []):
        hit = norm_map.get(_norm(cand))
        if hit is not None:
            return hit
    return None


def _numeric(df, key):
    col = _resolve(df, key)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _group_series(df, key):
    col = _resolve(df, key)
    if col is None:
        return None
    return df[col]


def _safe_div(num, den):
    den = den.where(den != 0)
    return num / den


def _group_z(series, groups):
    grp_mean = series.groupby(groups).transform("mean")
    grp_std = series.groupby(groups).transform("std")
    grp_std = grp_std.where(grp_std != 0)
    return (series - grp_mean) / grp_std


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def compute_derived_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    touches = _numeric(df, "touches_box")
    shots = _numeric(df, "shots")
    sot = _numeric(df, "sot_pct")
    conv = _numeric(df, "conv")
    runs = _numeric(df, "prog_runs")
    passes = _numeric(df, "prog_passes")
    off_d = _numeric(df, "off_duels")
    def_d = _numeric(df, "def_duels")
    xg = _numeric(df, "xg")
    mv = _numeric(df, "mv")
    inj_days = _numeric(df, "inj_days")
    inj_cnt = _numeric(df, "inj_cnt")
    height = _numeric(df, "height")
    tier = _group_series(df, "tier")

    # Box arrival percentile rank within tier
    if touches is not None and tier is not None:
        out["box_arrival_pct_rank_within_tier"] = touches.groupby(tier).rank(pct=True)
    else:
        out["box_arrival_pct_rank_within_tier"] = _nan_series(idx)

    # Shot volume z-score within tier
    if shots is not None and tier is not None:
        out["shot_volume_z_within_tier"] = _group_z(shots, tier)
    else:
        out["shot_volume_z_within_tier"] = _nan_series(idx)

    # Shots on target per 90
    if shots is not None and sot is not None:
        out["shots_on_target_per_90"] = shots * (sot / 100.0)
    else:
        out["shots_on_target_per_90"] = _nan_series(idx)

    # Box touch to shot ratio
    if shots is not None and touches is not None:
        out["box_touch_to_shot_ratio"] = _safe_div(shots, touches)
    else:
        out["box_touch_to_shot_ratio"] = _nan_series(idx)

    # Goal conversion z-score within tier
    if conv is not None and tier is not None:
        out["goal_conversion_z_within_tier"] = _group_z(conv, tier)
    else:
        out["goal_conversion_z_within_tier"] = _nan_series(idx)

    # Goal conversion gated by shot volume
    if conv is not None and shots is not None:
        out["goal_conversion_volume_gated"] = pd.Series(
            np.where(shots >= 1.0, conv, np.nan), index=idx, dtype="float64"
        )
    else:
        out["goal_conversion_volume_gated"] = _nan_series(idx)

    # Carry progression share
    if runs is not None and passes is not None:
        out["carry_progression_share"] = _safe_div(runs, runs + passes)
    else:
        out["carry_progression_share"] = _nan_series(idx)

    # Attacking duel share
    if off_d is not None and def_d is not None:
        out["attacking_duel_share"] = _safe_div(off_d, off_d + def_d)
    else:
        out["attacking_duel_share"] = _nan_series(idx)

    # xG per shot
    if xg is not None and shots is not None:
        out["xG_per_shot"] = _safe_div(xg, shots)
    else:
        out["xG_per_shot"] = _nan_series(idx)

    # Market value log relative to tier median
    if mv is not None and tier is not None:
        log_v = np.log(mv.where(mv > 0))
        tier_median = log_v.groupby(tier).transform("median")
        out["mv_end_log_rel_tier_median"] = log_v - tier_median
    else:
        out["mv_end_log_rel_tier_median"] = _nan_series(idx)

    # Injury severity per spell
    if inj_days is not None and inj_cnt is not None:
        out["injury_severity_per_spell"] = pd.Series(
            np.where(inj_cnt > 0, inj_days / inj_cnt, np.nan), index=idx, dtype="float64"
        )
    else:
        out["injury_severity_per_spell"] = _nan_series(idx)

    # Plausible height
    if height is not None:
        out["height_plausible_cm"] = pd.Series(
            np.where((height >= 150) & (height <= 215), height, np.nan),
            index=idx, dtype="float64",
        )
    else:
        out["height_plausible_cm"] = _nan_series(idx)

    return out