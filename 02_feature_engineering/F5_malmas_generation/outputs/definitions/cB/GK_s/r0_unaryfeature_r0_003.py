BASE_COLUMNS = {
    "save_rate": "Save rate, %",
    "prevented_goals": "Prevented goals per 90",
    "mv_end": "mv_end_eur",
    "age": "age",
    "minutes": "minutes",
    "inj_max_days": "inj_max_days",
    "inj_days_out": "inj_days_out",
    "height": "height",
}


def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _all_missing_float(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _all_missing_object(df):
    return pd.Series(np.nan, index=df.index, dtype="object")


def _save_rate_log_odds(df):
    if BASE_COLUMNS["save_rate"] not in df.columns:
        return _all_missing_float(df).rename("save_rate_log_odds")
    p = _numeric_column(df, BASE_COLUMNS["save_rate"]) / 100.0
    valid = p.where((p > 0) & (p < 1))
    out = np.log(valid / (1.0 - valid))
    return out.astype("float64").rename("save_rate_log_odds")


def _prevented_goals_positive_flag(df):
    if BASE_COLUMNS["prevented_goals"] not in df.columns:
        return _all_missing_float(df).rename("prevented_goals_positive_flag")
    x = _numeric_column(df, BASE_COLUMNS["prevented_goals"])
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out[x > 0] = 1.0
    out[x <= 0] = 0.0
    return out.rename("prevented_goals_positive_flag")


def _log10_market_value_end(df):
    if BASE_COLUMNS["mv_end"] not in df.columns:
        return _all_missing_float(df).rename("log10_market_value_end")
    mv = _numeric_column(df, BASE_COLUMNS["mv_end"])
    valid = mv.where(mv > 0)
    out = np.log10(valid)
    return out.astype("float64").rename("log10_market_value_end")


def _age_career_stage(df):
    if BASE_COLUMNS["age"] not in df.columns:
        return _all_missing_object(df).rename("age_career_stage")
    age = _numeric_column(df, BASE_COLUMNS["age"])
    out = pd.Series(np.nan, index=df.index, dtype="object")
    out[age < 22] = "development"
    out[(age >= 22) & (age < 25)] = "ascending"
    out[(age >= 25) & (age < 30)] = "prime"
    out[age >= 30] = "veteran"
    return out.rename("age_career_stage")


def _minutes_workload_band(df):
    if BASE_COLUMNS["minutes"] not in df.columns:
        return _all_missing_object(df).rename("minutes_workload_band")
    m = _numeric_column(df, BASE_COLUMNS["minutes"])
    out = pd.Series(np.nan, index=df.index, dtype="object")
    out[m < 900] = "fringe"
    out[(m >= 900) & (m < 2200)] = "rotation"
    out[(m >= 2200) & (m < 3150)] = "regular"
    out[m >= 3150] = "undisputed"
    return out.rename("minutes_workload_band")


def _major_injury_flag(df):
    if BASE_COLUMNS["inj_max_days"] not in df.columns:
        return _all_missing_float(df).rename("major_injury_flag")
    d = _numeric_column(df, BASE_COLUMNS["inj_max_days"])
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out[d >= 28] = 1.0
    out[d < 28] = 0.0
    return out.rename("major_injury_flag")


def _log1p_injury_days_out(df):
    if BASE_COLUMNS["inj_days_out"] not in df.columns:
        return _all_missing_float(df).rename("log1p_injury_days_out")
    d = _numeric_column(df, BASE_COLUMNS["inj_days_out"])
    valid = d.where(d > -1)
    out = np.log1p(valid)
    return out.astype("float64").rename("log1p_injury_days_out")


def _tall_goalkeeper_flag(df):
    if BASE_COLUMNS["height"] not in df.columns:
        return _all_missing_float(df).rename("tall_goalkeeper_flag")
    h = _numeric_column(df, BASE_COLUMNS["height"])
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out[h >= 193] = 1.0
    out[h < 193] = 0.0
    return out.rename("tall_goalkeeper_flag")


def build_derived_features(df):
    parts = [
        _save_rate_log_odds(df),
        _prevented_goals_positive_flag(df),
        _log10_market_value_end(df),
        _age_career_stage(df),
        _minutes_workload_band(df),
        _major_injury_flag(df),
        _log1p_injury_days_out(df),
        _tall_goalkeeper_flag(df),
    ]
    result = pd.concat(parts, axis=1)
    result.index = df.index
    return result