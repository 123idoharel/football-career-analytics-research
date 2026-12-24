def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    valid_denominator = denominator.where(denominator > 0)
    return numerator / valid_denominator


def _percent_product(value, percent):
    return value * percent / 100.0


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    xg_against_per_90 = _get_numeric(df, "xG against per 90")
    shots_against_per_90 = _get_numeric(df, "Shots against per 90")
    save_rate = _get_numeric(df, "Save rate, %")
    aerial_duels_per_90 = _get_numeric(df, "Aerial duels per 90")
    aerial_duels_won_pct = _get_numeric(df, "Aerial duels won, %")
    passes_per_90 = _get_numeric(df, "Passes per 90")
    accurate_passes_pct = _get_numeric(df, "Accurate passes, %")
    vertical_passes_per_90 = _get_numeric(df, "Vertical passes per 90")
    accurate_vertical_passes_pct = _get_numeric(df, "Accurate vertical passes, %")
    inj_days_out = _get_numeric(df, "inj_days_out")
    inj_count = _get_numeric(df, "inj_count")
    inj_max_days = _get_numeric(df, "inj_max_days")
    conceded_goals_per_90 = _get_numeric(df, "Conceded goals per 90")

    out["xg_per_shot_faced"] = _safe_divide(xg_against_per_90, shots_against_per_90)

    out["saves_per_90"] = _percent_product(shots_against_per_90, save_rate)

    out["aerial_duels_won_per_90"] = _percent_product(aerial_duels_per_90, aerial_duels_won_pct)

    out["completed_passes_per_90"] = _percent_product(passes_per_90, accurate_passes_pct)

    out["completed_vertical_passes_per_90"] = _percent_product(
        vertical_passes_per_90, accurate_vertical_passes_pct
    )

    out["avg_injury_spell_days"] = _safe_divide(inj_days_out, inj_count)

    out["injury_concentration"] = _safe_divide(inj_max_days, inj_days_out)

    out["goals_conceded_above_xg_per_90"] = conceded_goals_per_90 - xg_against_per_90

    return out