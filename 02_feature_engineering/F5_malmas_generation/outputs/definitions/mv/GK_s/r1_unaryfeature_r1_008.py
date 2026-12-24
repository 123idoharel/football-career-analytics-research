def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_result(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _log_mv_season_end_eur(df):
    name = "log_mv_season_end_eur"
    x = _numeric_column(df, "mv_season_end_eur")
    if x is None:
        return _missing_result(df, name)
    positive = x.where(x > 0)
    return np.log(positive).astype("float64").rename(name)


def _young_prospect_flag(df):
    name = "young_prospect_flag"
    x = _numeric_column(df, "age")
    if x is None:
        return _missing_result(df, name)
    flag = (x <= 21).astype("float64").where(x.notna())
    return flag.rename(name)


def _long_term_injury_flag(df):
    name = "long_term_injury_flag"
    x = _numeric_column(df, "inj_max_days")
    if x is None:
        return _missing_result(df, name)
    flag = (x >= 60).astype("float64").where(x.notna())
    return flag.rename(name)


def _log1p_minutes(df):
    name = "log1p_minutes"
    x = _numeric_column(df, "minutes")
    if x is None:
        return _missing_result(df, name)
    non_negative = x.where(x >= 0)
    return np.log1p(non_negative).astype("float64").rename(name)


def _tall_goalkeeper_flag(df):
    name = "tall_goalkeeper_flag"
    x = _numeric_column(df, "height")
    if x is None:
        return _missing_result(df, name)
    valid = x.where(x > 0)
    flag = (valid >= 190).astype("float64").where(valid.notna())
    return flag.rename(name)


def _recurrent_injury_flag(df):
    name = "recurrent_injury_flag"
    x = _numeric_column(df, "inj_count")
    if x is None:
        return _missing_result(df, name)
    flag = (x >= 2).astype("float64").where(x.notna())
    return flag.rename(name)


def derive_features(df):
    builders = [
        _log_mv_season_end_eur,
        _young_prospect_flag,
        _long_term_injury_flag,
        _log1p_minutes,
        _tall_goalkeeper_flag,
        _recurrent_injury_flag,
    ]
    columns = [builder(df) for builder in builders]
    result = pd.concat(columns, axis=1)
    result.index = df.index
    return result