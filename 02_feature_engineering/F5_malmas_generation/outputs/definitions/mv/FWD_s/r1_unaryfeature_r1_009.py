def _get_numeric_column(df, column_name):
    """Return a numeric Series for the column, or an all-NaN Series if it is absent."""
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _log1p_safe(series):
    """log1p with values <= -1 (undefined) mapped to NaN; NaN is preserved."""
    valid = series.where(series > -1)
    return pd.Series(np.log1p(valid.to_numpy(dtype="float64")), index=series.index)


def _age_career_stage(age):
    conditions = [
        age <= 21,
        age <= 24,
        age <= 28,
        age <= 31,
        age > 31,
    ]
    choices = [0, 1, 2, 3, 4]
    stage = np.select(conditions, choices, default=np.nan).astype("float64")
    stage = np.where(age.isna(), np.nan, stage)
    return pd.Series(stage, index=age.index)


def _scores_header_flag(head_goals):
    flag = (head_goals > 0).astype("float64")
    flag = np.where(head_goals.isna(), np.nan, flag)
    return pd.Series(flag, index=head_goals.index)


def _offensive_duel_logit(pct):
    p = (pct / 100.0).clip(lower=0.005, upper=0.995)
    logit = np.log(p / (1.0 - p))
    return pd.Series(np.asarray(logit, dtype="float64"), index=pct.index)


def _height_plausible(height):
    plausible = height.where((height >= 150) & (height <= 215))
    return pd.Series(plausible.to_numpy(dtype="float64"), index=height.index)


def derive_features(df):
    required_columns = [
        "age",
        "inj_days_out",
        "Head goals per 90",
        "minutes",
        "Offensive duels won, %",
        "height",
        "Accelerations per 90",
        "Dribbles per 90",
    ]
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        # Missing base columns yield NaN-valued derived features rather than errors.
        pass

    age = _get_numeric_column(df, "age")
    inj_days = _get_numeric_column(df, "inj_days_out")
    head_goals = _get_numeric_column(df, "Head goals per 90")
    minutes = _get_numeric_column(df, "minutes")
    offensive_duels = _get_numeric_column(df, "Offensive duels won, %")
    height = _get_numeric_column(df, "height")
    accelerations = _get_numeric_column(df, "Accelerations per 90")
    dribbles = _get_numeric_column(df, "Dribbles per 90")

    result = pd.DataFrame(index=df.index)
    result["age_career_stage"] = _age_career_stage(age)
    result["log1p_injury_days_out"] = _log1p_safe(inj_days)
    result["scores_headers_flag"] = _scores_header_flag(head_goals)
    result["log1p_minutes_played"] = _log1p_safe(minutes)
    result["offensive_duel_win_logit"] = _offensive_duel_logit(offensive_duels)
    result["height_plausible_cm"] = _height_plausible(height)
    result["log1p_accelerations_per90"] = _log1p_safe(accelerations)
    result["log1p_dribble_volume"] = _log1p_safe(dribbles)

    return result