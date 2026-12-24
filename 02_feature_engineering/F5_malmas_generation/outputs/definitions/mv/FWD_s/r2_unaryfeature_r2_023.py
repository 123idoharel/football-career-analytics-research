def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_div(num, den):
    den = den.where(den != 0)
    return num / den


def _group_z(series, groups):
    grp_mean = series.groupby(groups).transform("mean")
    grp_std = series.groupby(groups).transform("std").where(lambda s: s != 0)
    return (series - grp_mean) / grp_std


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    touches_box = "Touches in box per 90"
    shots = "Shots per 90"
    sot_pct = "Shots on target, %"
    conv = "Goal conversion, %"
    prog_runs = "Progressive runs per 90"
    prog_passes = "Progressive passes per 90"
    off_duels = "Offensive duels per 90"
    def_duels = "Defensive duels per 90"
    xg = "xG per 90"
    mv = "mv_season_end_eur"
    tier = "tier"
    inj_days = "inj_days_out"
    inj_cnt = "inj_count"
    height = "height"

    # Touches in box percentile rank within tier
    if _has_columns(df, [touches_box, tier]):
        x = pd.to_numeric(df[touches_box], errors="coerce")
        out["box_arrival_pct_rank_within_tier"] = (
            x.groupby(df[tier]).rank(pct=True)
        )

    # Shot volume z-score within tier
    if _has_columns(df, [shots, tier]):
        s = pd.to_numeric(df[shots], errors="coerce")
        out["shot_volume_z_within_tier"] = _group_z(s, df[tier])

    # Shots on target per 90
    if _has_columns(df, [shots, sot_pct]):
        s = pd.to_numeric(df[shots], errors="coerce")
        p = pd.to_numeric(df[sot_pct], errors="coerce")
        out["shots_on_target_per_90"] = s * (p / 100.0)

    # Box touch to shot ratio
    if _has_columns(df, [shots, touches_box]):
        s = pd.to_numeric(df[shots], errors="coerce")
        t = pd.to_numeric(df[touches_box], errors="coerce")
        out["box_touch_to_shot_ratio"] = _safe_div(s, t)

    # Goal conversion z-score within tier
    if _has_columns(df, [conv, tier]):
        c = pd.to_numeric(df[conv], errors="coerce")
        out["goal_conversion_z_within_tier"] = _group_z(c, df[tier])

    # Goal conversion gated by shot volume
    if _has_columns(df, [conv, shots]):
        c = pd.to_numeric(df[conv], errors="coerce")
        s = pd.to_numeric(df[shots], errors="coerce")
        out["goal_conversion_volume_gated"] = pd.Series(
            np.where(s >= 1.0, c, np.nan), index=df.index
        )

    # Carry progression share
    if _has_columns(df, [prog_runs, prog_passes]):
        r = pd.to_numeric(df[prog_runs], errors="coerce")
        p = pd.to_numeric(df[prog_passes], errors="coerce")
        out["carry_progression_share"] = _safe_div(r, r + p)

    # Attacking duel share
    if _has_columns(df, [off_duels, def_duels]):
        o = pd.to_numeric(df[off_duels], errors="coerce")
        d = pd.to_numeric(df[def_duels], errors="coerce")
        out["attacking_duel_share"] = _safe_div(o, o + d)

    # xG per shot
    if _has_columns(df, [xg, shots]):
        x = pd.to_numeric(df[xg], errors="coerce")
        s = pd.to_numeric(df[shots], errors="coerce")
        out["xG_per_shot"] = _safe_div(x, s)

    # Market value log relative to tier median
    if _has_columns(df, [mv, tier]):
        v = pd.to_numeric(df[mv], errors="coerce")
        log_v = np.log(v.where(v > 0))
        tier_median = log_v.groupby(df[tier]).transform("median")
        out["mv_end_log_rel_tier_median"] = log_v - tier_median

    # Injury severity per spell
    if _has_columns(df, [inj_days, inj_cnt]):
        d = pd.to_numeric(df[inj_days], errors="coerce")
        c = pd.to_numeric(df[inj_cnt], errors="coerce")
        out["injury_severity_per_spell"] = pd.Series(
            np.where(c > 0, d / c, np.nan), index=df.index
        )

    # Plausible height
    if _has_columns(df, [height]):
        h = pd.to_numeric(df[height], errors="coerce")
        out["height_plausible_cm"] = pd.Series(
            np.where((h >= 150) & (h <= 215), h, np.nan), index=df.index
        )

    return out