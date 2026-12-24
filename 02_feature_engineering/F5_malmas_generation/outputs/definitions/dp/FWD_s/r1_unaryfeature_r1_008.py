def _safe_series(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: '{col}'")
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numer, denom):
    denom = denom.where(denom != 0)
    return numer / denom


def _pct_to_frac(pct):
    return pct / 100.0


def derive_features(df):
    required = [
        "xG per 90", "Shots per 90", "Goals per 90",
        "Shots on target, %",
        "Offensive duels per 90", "Offensive duels won, %",
        "Aerial duels per 90", "Aerial duels won, %",
        "Smart passes per 90", "Accurate smart passes, %",
        "Through passes per 90", "Accurate through passes, %",
        "Progressive passes per 90", "Accurate progressive passes, %",
        "Passes to penalty area per 90", "Accurate passes to penalty area, %",
        "minutes", "matches",
        "mv_pre_transfer_eur", "mv_season_start_eur",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Required base columns missing: {missing}")

    xg90 = _safe_series(df, "xG per 90")
    shots90 = _safe_series(df, "Shots per 90")
    goals90 = _safe_series(df, "Goals per 90")
    sot_pct = _safe_series(df, "Shots on target, %")
    off_duels90 = _safe_series(df, "Offensive duels per 90")
    off_duels_pct = _safe_series(df, "Offensive duels won, %")
    aer_duels90 = _safe_series(df, "Aerial duels per 90")
    aer_duels_pct = _safe_series(df, "Aerial duels won, %")
    sp90 = _safe_series(df, "Smart passes per 90")
    sp_pct = _safe_series(df, "Accurate smart passes, %")
    tp90 = _safe_series(df, "Through passes per 90")
    tp_pct = _safe_series(df, "Accurate through passes, %")
    pp90 = _safe_series(df, "Progressive passes per 90")
    pp_pct = _safe_series(df, "Accurate progressive passes, %")
    pen90 = _safe_series(df, "Passes to penalty area per 90")
    pen_pct = _safe_series(df, "Accurate passes to penalty area, %")
    minutes = _safe_series(df, "minutes")
    matches = _safe_series(df, "matches")
    mv_pre = _safe_series(df, "mv_pre_transfer_eur")
    mv_start = _safe_series(df, "mv_season_start_eur")

    out = pd.DataFrame(index=df.index)

    out["xg_per_shot"] = _safe_ratio(xg90, shots90)
    out["finishing_over_xg_per_90"] = goals90 - xg90
    out["shots_on_target_per_90"] = shots90 * _pct_to_frac(sot_pct)
    out["successful_offensive_duels_per_90"] = off_duels90 * _pct_to_frac(off_duels_pct)
    out["successful_aerial_duels_per_90"] = aer_duels90 * _pct_to_frac(aer_duels_pct)
    out["successful_smart_passes_per_90"] = sp90 * _pct_to_frac(sp_pct)
    out["successful_through_passes_per_90"] = tp90 * _pct_to_frac(tp_pct)
    out["successful_progressive_passes_per_90"] = pp90 * _pct_to_frac(pp_pct)
    out["successful_penalty_area_passes_per_90"] = pen90 * _pct_to_frac(pen_pct)
    out["minutes_per_appearance"] = _safe_ratio(minutes, matches)
    out["market_value_momentum"] = _safe_ratio(mv_pre, mv_start)

    return out[[
        "xg_per_shot",
        "finishing_over_xg_per_90",
        "shots_on_target_per_90",
        "successful_offensive_duels_per_90",
        "successful_aerial_duels_per_90",
        "successful_smart_passes_per_90",
        "successful_through_passes_per_90",
        "successful_progressive_passes_per_90",
        "successful_penalty_area_passes_per_90",
        "minutes_per_appearance",
        "market_value_momentum",
    ]]