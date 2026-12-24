def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base_columns: {missing}")


def _safe_ratio(numer, denom):
    numer = pd.to_numeric(numer, errors="coerce")
    denom = pd.to_numeric(denom, errors="coerce")
    result = numer / denom.where(denom != 0)
    return result.where(denom.notna() & (denom != 0) & numer.notna())


def build_derived_features(df):
    required = [
        "xG per 90", "Shots per 90",
        "Non-penalty goals per 90",
        "xA per 90", "Key passes per 90",
        "Goals per 90", "Touches in box per 90",
        "Offensive duels per 90", "Duels per 90",
        "Penalties taken",
        "Head goals per 90",
        "mv_season_start_eur", "mv_season_end_eur",
        "height",
    ]
    _check_columns(df, required)

    xg = pd.to_numeric(df["xG per 90"], errors="coerce")
    shots = pd.to_numeric(df["Shots per 90"], errors="coerce")
    npg = pd.to_numeric(df["Non-penalty goals per 90"], errors="coerce")
    xa = pd.to_numeric(df["xA per 90"], errors="coerce")
    kp = pd.to_numeric(df["Key passes per 90"], errors="coerce")
    goals = pd.to_numeric(df["Goals per 90"], errors="coerce")
    box = pd.to_numeric(df["Touches in box per 90"], errors="coerce")
    off_duels = pd.to_numeric(df["Offensive duels per 90"], errors="coerce")
    duels = pd.to_numeric(df["Duels per 90"], errors="coerce")
    pens = pd.to_numeric(df["Penalties taken"], errors="coerce")
    head = pd.to_numeric(df["Head goals per 90"], errors="coerce")
    mv_start = pd.to_numeric(df["mv_season_start_eur"], errors="coerce")
    mv_end = pd.to_numeric(df["mv_season_end_eur"], errors="coerce")
    height = pd.to_numeric(df["height"], errors="coerce")

    out = pd.DataFrame(index=df.index)

    out["xG_per_shot"] = _safe_ratio(xg, shots)

    out["finishing_over_expectation"] = npg - xg

    out["xA_per_key_pass"] = _safe_ratio(xa, kp)

    out["goals_per_box_touch"] = _safe_ratio(goals, box)

    out["offensive_duel_share"] = _safe_ratio(off_duels, duels)

    is_pen = pd.Series(np.nan, index=df.index, dtype="float64")
    is_pen = is_pen.mask(pens.notna() & (pens > 0), 1.0)
    is_pen = is_pen.mask(pens.notna() & (pens == 0), 0.0)
    out["is_penalty_taker"] = is_pen

    out["log1p_head_goals_per_90"] = np.log1p(head.where(head > -1))

    valid_change = mv_start.notna() & mv_end.notna() & (mv_start > 0) & (mv_end > 0)
    change = pd.Series(np.nan, index=df.index, dtype="float64")
    change = change.mask(
        valid_change,
        np.log(mv_end.where(valid_change) / mv_start.where(valid_change)),
    )
    out["log_valuation_change_in_season"] = change

    out["height_clean_cm"] = height.where(height > 0)

    return out