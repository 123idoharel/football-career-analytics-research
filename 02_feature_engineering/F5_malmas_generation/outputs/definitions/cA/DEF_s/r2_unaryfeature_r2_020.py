def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _clean_inf(s):
    return s.replace([np.inf, -np.inf], np.nan)


def _tier_z(values, tier):
    grp = values.groupby(tier)
    mean = grp.transform("mean")
    std = grp.transform("std")
    cnt = grp.transform("count")
    z = (values - mean) / std
    valid = (cnt >= 2) & std.notna() & (std != 0)
    return _clean_inf(z.where(valid))


def _tier_ratio_to_median(values, tier):
    grp = values.groupby(tier)
    med = grp.transform("median")
    valid = med.notna() & (med != 0)
    ratio = values / med
    return _clean_inf(ratio.where(valid))


def _safe_ratio(num, den):
    valid = den.notna() & (den != 0)
    return _clean_inf((num / den).where(valid))


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    nan_series = pd.Series(np.nan, index=df.index, dtype=float)

    has_tier = "tier" in df.columns
    tier = df["tier"] if has_tier else None

    # 1. interceptions_z_within_tier
    req = ["Interceptions per 90"]
    if has_tier and _has_columns(df, req):
        out["interceptions_z_within_tier"] = _tier_z(_num(df, "Interceptions per 90"), tier)
    else:
        out["interceptions_z_within_tier"] = nan_series

    # 2. progressive_passes_z_within_tier
    req = ["Progressive passes per 90"]
    if has_tier and _has_columns(df, req):
        out["progressive_passes_z_within_tier"] = _tier_z(_num(df, "Progressive passes per 90"), tier)
    else:
        out["progressive_passes_z_within_tier"] = nan_series

    # 3. aerial_duel_volume_ratio_to_tier_median
    req = ["Aerial duels per 90"]
    if has_tier and _has_columns(df, req):
        out["aerial_duel_volume_ratio_to_tier_median"] = _tier_ratio_to_median(
            _num(df, "Aerial duels per 90"), tier
        )
    else:
        out["aerial_duel_volume_ratio_to_tier_median"] = nan_series

    # 4. completed_defensive_duels_per_90
    req = ["Defensive duels per 90", "Defensive duels won, %"]
    if _has_columns(df, req):
        out["completed_defensive_duels_per_90"] = (
            _num(df, "Defensive duels per 90") * (_num(df, "Defensive duels won, %") / 100.0)
        )
    else:
        out["completed_defensive_duels_per_90"] = nan_series

    # 5. completed_passes_per_90
    req = ["Passes per 90", "Accurate passes, %"]
    if _has_columns(df, req):
        out["completed_passes_per_90"] = (
            _num(df, "Passes per 90") * (_num(df, "Accurate passes, %") / 100.0)
        )
    else:
        out["completed_passes_per_90"] = nan_series

    # 6. completed_long_passes_per_90
    req = ["Long passes per 90", "Accurate long passes, %"]
    if _has_columns(df, req):
        out["completed_long_passes_per_90"] = (
            _num(df, "Long passes per 90") * (_num(df, "Accurate long passes, %") / 100.0)
        )
    else:
        out["completed_long_passes_per_90"] = nan_series

    # 7. completed_offensive_duels_per_90
    req = ["Offensive duels per 90", "Offensive duels won, %"]
    if _has_columns(df, req):
        out["completed_offensive_duels_per_90"] = (
            _num(df, "Offensive duels per 90") * (_num(df, "Offensive duels won, %") / 100.0)
        )
    else:
        out["completed_offensive_duels_per_90"] = nan_series

    # 8. header_goal_share_of_goals
    req = ["Head goals per 90", "Goals per 90"]
    if _has_columns(df, req):
        out["header_goal_share_of_goals"] = _safe_ratio(
            _num(df, "Head goals per 90"), _num(df, "Goals per 90")
        )
    else:
        out["header_goal_share_of_goals"] = nan_series

    # 9. completed_progressive_passes_z_within_tier
    req = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if has_tier and _has_columns(df, req):
        volume = _num(df, "Progressive passes per 90") * (
            _num(df, "Accurate progressive passes, %") / 100.0
        )
        out["completed_progressive_passes_z_within_tier"] = _tier_z(volume, tier)
    else:
        out["completed_progressive_passes_z_within_tier"] = nan_series

    return out