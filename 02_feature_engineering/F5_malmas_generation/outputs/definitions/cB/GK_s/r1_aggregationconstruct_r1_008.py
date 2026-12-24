def _safe_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return None


def _missing_base_columns(df, required):
    return [c for c in required if c not in df.columns]


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # saves_per_90
    req = ["Save rate, %", "Shots against per 90"]
    if not _missing_base_columns(df, req):
        save_rate = _safe_column(df, "Save rate, %")
        shots = _safe_column(df, "Shots against per 90")
        out["saves_per_90"] = shots * save_rate / 100
    else:
        out["saves_per_90"] = np.nan

    # exits_per_shot_against
    req = ["Exits per 90", "Shots against per 90"]
    if not _missing_base_columns(df, req):
        exits = _safe_column(df, "Exits per 90")
        shots = _safe_column(df, "Shots against per 90")
        valid = shots > 0
        out["exits_per_shot_against"] = (exits / shots).where(valid)
    else:
        out["exits_per_shot_against"] = np.nan

    # avg_injury_spell_days
    req = ["inj_days_out", "inj_count"]
    if not _missing_base_columns(df, req):
        days = _safe_column(df, "inj_days_out")
        count = _safe_column(df, "inj_count")
        valid = count > 0
        out["avg_injury_spell_days"] = (days / count).where(valid)
    else:
        out["avg_injury_spell_days"] = np.nan

    # build_up_vs_range_accuracy_gap
    req = ["Accurate short / medium passes, %", "Accurate long passes, %"]
    if not _missing_base_columns(df, req):
        short_acc = _safe_column(df, "Accurate short / medium passes, %")
        long_acc = _safe_column(df, "Accurate long passes, %")
        out["build_up_vs_range_accuracy_gap"] = short_acc - long_acc
    else:
        out["build_up_vs_range_accuracy_gap"] = np.nan

    # completed_vertical_passes_per_90
    req = ["Vertical passes per 90", "Accurate vertical passes, %"]
    if not _missing_base_columns(df, req):
        vp = _safe_column(df, "Vertical passes per 90")
        vacc = _safe_column(df, "Accurate vertical passes, %")
        out["completed_vertical_passes_per_90"] = vp * vacc / 100
    else:
        out["completed_vertical_passes_per_90"] = np.nan

    # aerial_duels_won_per_90
    req = ["Aerial duels per 90", "Aerial duels won, %"]
    if not _missing_base_columns(df, req):
        ad = _safe_column(df, "Aerial duels per 90")
        adw = _safe_column(df, "Aerial duels won, %")
        out["aerial_duels_won_per_90"] = ad * adw / 100
    else:
        out["aerial_duels_won_per_90"] = np.nan

    return out