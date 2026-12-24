_COLS = {
    "touches_box": "Touches in box per 90",
    "shots": "Shots per 90",
    "sot_pct": "Shots on target, %",
    "conv": "Goal conversion, %",
    "prog_runs": "Progressive runs per 90",
    "prog_passes": "Progressive passes per 90",
    "off_duels": "Offensive duels per 90",
    "def_duels": "Defensive duels per 90",
    "xg": "xG per 90",
    "mv": "mv_season_end_eur",
    "tier": "tier",
    "inj_days": "inj_days_out",
    "inj_cnt": "inj_count",
    "height": "height",
}


def _get_num(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _get_tier(df):
    if _COLS["tier"] not in df.columns:
        return None
    return df[_COLS["tier"]]


def _nan(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _safe_div(num, den):
    den = den.where(den != 0)
    return num / den


def _group_z(values, tier):
    tmp = pd.DataFrame({"v": values, "g": tier})
    grp_mean = tmp.groupby("g")["v"].transform("mean")
    grp_std = tmp.groupby("g")["v"].transform("std")
    grp_std = grp_std.where(grp_std != 0)
    return (values - grp_mean) / grp_std


def compute_derived_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    touches = _get_num(df, _COLS["touches_box"])
    shots = _get_num(df, _COLS["shots"])
    sot = _get_num(df, _COLS["sot_pct"])
    conv = _get_num(df, _COLS["conv"])
    runs = _get_num(df, _COLS["prog_runs"])
    passes = _get_num(df, _COLS["prog_passes"])
    off_d = _get_num(df, _COLS["off_duels"])
    def_d = _get_num(df, _COLS["def_duels"])
    xg = _get_num(df, _COLS["xg"])
    mv = _get_num(df, _COLS["mv"])
    inj_days = _get_num(df, _COLS["inj_days"])
    inj_cnt = _get_num(df, _COLS["inj_cnt"])
    height = _get_num(df, _COLS["height"])
    tier = _get_tier(df)

    # Box arrival percentile rank within tier
    if touches is not None and tier is not None:
        tmp = pd.DataFrame({"v": touches, "g": tier})
        out["box_arrival_pct_rank_within_tier"] = tmp.groupby("g")["v"].rank(pct=True)
    else:
        out["box_arrival_pct_rank_within_tier"] = _nan(idx)

    # Shot volume z-score within tier
    if shots is not None and tier is not None:
        out["shot_volume_z_within_tier"] = _group_z(shots, tier)
    else:
        out["shot_volume_z_within_tier"] = _nan(idx)

    # Shots on target per 90
    if shots is not None and sot is not None:
        out["shots_on_target_per_90"] = shots * (sot / 100.0)
    else:
        out["shots_on_target_per_90"] = _nan(idx)

    # Box touch to shot ratio
    if shots is not None and touches is not None:
        out["box_touch_to_shot_ratio"] = _safe_div(shots, touches)
    else:
        out["box_touch_to_shot_ratio"] = _nan(idx)

    # Goal conversion z-score within tier
    if conv is not None and tier is not None:
        out["goal_conversion_z_within_tier"] = _group_z(conv, tier)
    else:
        out["goal_conversion_z_within_tier"] = _nan(idx)

    # Goal conversion gated by shot volume
    if conv is not None and shots is not None:
        gate = shots >= 1.0
        out["goal_conversion_volume_gated"] = conv.where(gate)
    else:
        out["goal_conversion_volume_gated"] = _nan(idx)

    # Carry progression share
    if runs is not None and passes is not None:
        out["carry_progression_share"] = _safe_div(runs, runs + passes)
    else:
        out["carry_progression_share"] = _nan(idx)

    # Attacking duel share
    if off_d is not None and def_d is not None:
        out["attacking_duel_share"] = _safe_div(off_d, off_d + def_d)
    else:
        out["attacking_duel_share"] = _nan(idx)

    # xG per shot
    if xg is not None and shots is not None:
        out["xG_per_shot"] = _safe_div(xg, shots)
    else:
        out["xG_per_shot"] = _nan(idx)

    # Market value log relative to tier median
    if mv is not None and tier is not None:
        log_v = np.log(mv.where(mv > 0))
        tmp = pd.DataFrame({"v": log_v, "g": tier})
        tier_median = tmp.groupby("g")["v"].transform("median")
        out["mv_end_log_rel_tier_median"] = log_v - tier_median
    else:
        out["mv_end_log_rel_tier_median"] = _nan(idx)

    # Injury severity per spell
    if inj_days is not None and inj_cnt is not None:
        out["injury_severity_per_spell"] = (inj_days / inj_cnt).where(inj_cnt > 0)
    else:
        out["injury_severity_per_spell"] = _nan(idx)

    # Plausible height
    if height is not None:
        out["height_plausible_cm"] = height.where((height >= 150) & (height <= 215))
    else:
        out["height_plausible_cm"] = _nan(idx)

    return out