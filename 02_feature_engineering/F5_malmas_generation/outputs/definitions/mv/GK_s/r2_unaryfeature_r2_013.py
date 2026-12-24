def _get_numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _masked_flag(source, condition):
    flag = condition.astype("float64")
    return flag.where(source.notna(), np.nan)


def _squared_distance(source, center):
    return (source - center) ** 2


def compute_features(df):
    age = _get_numeric_column(df, "age")
    long_pass = _get_numeric_column(df, "Average long pass length, m")
    shots_against = _get_numeric_column(df, "Shots against per 90")
    short_pass_acc = _get_numeric_column(df, "Accurate short / medium passes, %")
    clean_sheet = _get_numeric_column(df, "clean_sheet_rate")
    inj_count = _get_numeric_column(df, "inj_count")
    minutes = _get_numeric_column(df, "minutes")

    out = pd.DataFrame(index=df.index)

    out["age_late_career_flag"] = _masked_flag(age, age >= 32)

    out["long_pass_length_distance_sq"] = _squared_distance(long_pass, 50.13)

    out["shots_against_workload_distance_sq"] = _squared_distance(shots_against, 4.16)

    out["elite_short_build_up_flag"] = _masked_flag(short_pass_acc, short_pass_acc >= 98)

    out["clean_sheet_drought_flag"] = _masked_flag(clean_sheet, clean_sheet == 0)

    out["any_injury_spell_flag"] = _masked_flag(inj_count, inj_count > 0)

    out["low_minutes_season_flag"] = _masked_flag(minutes, minutes < 900)

    return out