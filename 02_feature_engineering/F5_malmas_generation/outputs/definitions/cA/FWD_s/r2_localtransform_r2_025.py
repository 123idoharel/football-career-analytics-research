def _get_numeric_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col_name], errors="coerce").astype("float64")


def _all_columns_present(df, required_cols):
    return all(col in df.columns for col in required_cols)


def _safe_divide_positive(numerator, denominator):
    valid_denominator = denominator.where(denominator > 0)
    return numerator / valid_denominator


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # xa_per_key_pass
    base_cols = ["xA per 90", "Key passes per 90"]
    if _all_columns_present(df, base_cols):
        xa = _get_numeric_column(df, "xA per 90")
        kp = _get_numeric_column(df, "Key passes per 90")
        out["xa_per_key_pass"] = _safe_divide_positive(xa, kp)
    else:
        out["xa_per_key_pass"] = np.nan

    # offensive_duels_won_per_90
    base_cols = ["Offensive duels per 90", "Offensive duels won, %"]
    if _all_columns_present(df, base_cols):
        od = _get_numeric_column(df, "Offensive duels per 90")
        odw = _get_numeric_column(df, "Offensive duels won, %")
        out["offensive_duels_won_per_90"] = od * odw / 100
    else:
        out["offensive_duels_won_per_90"] = np.nan

    # goals_per_shot_on_target
    base_cols = ["Goals per 90", "Shots per 90", "Shots on target, %"]
    if _all_columns_present(df, base_cols):
        goals = _get_numeric_column(df, "Goals per 90")
        shots = _get_numeric_column(df, "Shots per 90")
        sot_pct = _get_numeric_column(df, "Shots on target, %")
        shots_on_target = shots * sot_pct / 100
        out["goals_per_shot_on_target"] = _safe_divide_positive(goals, shots_on_target)
    else:
        out["goals_per_shot_on_target"] = np.nan

    # shots_per_box_touch
    base_cols = ["Shots per 90", "Touches in box per 90"]
    if _all_columns_present(df, base_cols):
        shots = _get_numeric_column(df, "Shots per 90")
        box_touches = _get_numeric_column(df, "Touches in box per 90")
        out["shots_per_box_touch"] = _safe_divide_positive(shots, box_touches)
    else:
        out["shots_per_box_touch"] = np.nan

    # injury_spell_concentration
    base_cols = ["inj_max_days", "inj_days_out"]
    if _all_columns_present(df, base_cols):
        inj_max = _get_numeric_column(df, "inj_max_days")
        inj_out = _get_numeric_column(df, "inj_days_out")
        out["injury_spell_concentration"] = _safe_divide_positive(inj_max, inj_out)
    else:
        out["injury_spell_concentration"] = np.nan

    # defensive_duels_won_per_90
    base_cols = ["Defensive duels per 90", "Defensive duels won, %"]
    if _all_columns_present(df, base_cols):
        dd = _get_numeric_column(df, "Defensive duels per 90")
        ddw = _get_numeric_column(df, "Defensive duels won, %")
        out["defensive_duels_won_per_90"] = dd * ddw / 100
    else:
        out["defensive_duels_won_per_90"] = np.nan

    # deep_cross_completion_share
    base_cols = ["Deep completed crosses per 90", "Crosses per 90"]
    if _all_columns_present(df, base_cols):
        deep = _get_numeric_column(df, "Deep completed crosses per 90")
        crosses = _get_numeric_column(df, "Crosses per 90")
        out["deep_cross_completion_share"] = _safe_divide_positive(deep, crosses)
    else:
        out["deep_cross_completion_share"] = np.nan

    return out