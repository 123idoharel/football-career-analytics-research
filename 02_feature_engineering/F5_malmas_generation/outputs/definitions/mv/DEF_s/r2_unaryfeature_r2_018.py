def _safe_log1p_column(df, col):
    s = pd.to_numeric(df[col], errors="coerce").astype(float)
    s = s.where(s > -1)
    return np.log1p(s)


def _safe_binary_positive(df, col):
    s = pd.to_numeric(df[col], errors="coerce").astype(float)
    out = (s > 0).astype(float)
    out[s.isna()] = np.nan
    return out


def derive_features(df):
    required = [
        "Smart passes per 90",
        "Passes to penalty area per 90",
        "Fouls suffered per 90",
        "Dribbles per 90",
        "inj_count",
        "inj_max_days",
        "Yellow cards per 90",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base columns: {missing}")

    out = pd.DataFrame(index=df.index)

    out["log1p_smart_passes_per_90"] = _safe_log1p_column(df, "Smart passes per 90")
    out["log1p_passes_to_penalty_area_per_90"] = _safe_log1p_column(df, "Passes to penalty area per 90")
    out["log1p_fouls_suffered_per_90"] = _safe_log1p_column(df, "Fouls suffered per 90")
    out["log1p_dribbles_per_90"] = _safe_log1p_column(df, "Dribbles per 90")
    out["any_injury_spell_flag"] = _safe_binary_positive(df, "inj_count")
    out["log1p_inj_max_days"] = _safe_log1p_column(df, "inj_max_days")
    out["log1p_yellow_cards_per_90"] = _safe_log1p_column(df, "Yellow cards per 90")

    return out