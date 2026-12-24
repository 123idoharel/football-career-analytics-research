def _safe_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    required_map = {
        "saves_per_90": ["Shots against per 90", "Save rate, %"],
        "long_pass_distance_volume_per_90": ["Long passes per 90", "Average long pass length, m"],
        "completed_vertical_passes_per_90": ["Vertical passes per 90", "Accurate vertical passes, %"],
        "goals_prevented_per_shot_faced": ["Prevented goals per 90", "Shots against per 90"],
        "injury_time_concentration": ["inj_max_days", "inj_days_out"],
    }

    all_required = sorted({c for cols in required_map.values() for c in cols})
    missing_all = _check_columns(df, all_required)
    if missing_all:
        raise ValueError(f"Missing required base columns: {missing_all}")

    shots_against = _safe_numeric(df, "Shots against per 90")
    save_rate = _safe_numeric(df, "Save rate, %")
    out["saves_per_90"] = shots_against * save_rate / 100

    long_passes = _safe_numeric(df, "Long passes per 90")
    long_pass_len = _safe_numeric(df, "Average long pass length, m")
    out["long_pass_distance_volume_per_90"] = long_passes * long_pass_len

    vert_passes = _safe_numeric(df, "Vertical passes per 90")
    vert_acc = _safe_numeric(df, "Accurate vertical passes, %")
    out["completed_vertical_passes_per_90"] = vert_passes * vert_acc / 100

    prevented = _safe_numeric(df, "Prevented goals per 90")
    shots_den = shots_against.where(shots_against > 0)
    out["goals_prevented_per_shot_faced"] = prevented / shots_den

    inj_max = _safe_numeric(df, "inj_max_days")
    inj_total = _safe_numeric(df, "inj_days_out")
    inj_den = inj_total.where(inj_total > 0)
    out["injury_time_concentration"] = inj_max / inj_den

    return out