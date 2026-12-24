def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _log10_mv_season_end(df):
    name = "log10_mv_season_end"
    s = _numeric_column(df, "mv_season_end_eur")
    if s is None:
        return _nan_series(df.index).rename(name)
    positive = s.where(s > 0)
    return np.log10(positive).astype("float64").rename(name)


def _years_past_peak(df):
    name = "years_past_peak"
    age = _numeric_column(df, "age")
    if age is None:
        return _nan_series(df.index).rename(name)
    return (age - 26).clip(lower=0).astype("float64").rename(name)


def _age_career_stage(df):
    name = "age_career_stage"
    age = _numeric_column(df, "age")
    if age is None:
        return pd.Series([None] * len(df), index=df.index, dtype="object", name=name)
    conditions = [
        age <= 21,
        (age > 21) & (age < 26),
        (age >= 26) & (age < 30),
        age >= 30,
    ]
    choices = ["developing", "ascending", "prime", "veteran"]
    values = np.select(conditions, choices, default=None)
    result = pd.Series(values, index=df.index, dtype="object", name=name)
    result[age.isna()] = None
    return result


def _season_unavailability_share(df):
    name = "season_unavailability_share"
    days = _numeric_column(df, "inj_days_out")
    if days is None:
        return _nan_series(df.index).rename(name)
    return (days / 365.0).clip(upper=1.0).astype("float64").rename(name)


def _no_dribble_profile(df):
    name = "no_dribble_profile"
    s = _numeric_column(df, "Dribbles per 90")
    if s is None:
        return _nan_series(df.index).rename(name)
    out = pd.Series(np.nan, index=df.index, dtype="float64", name=name)
    out[s == 0] = 1.0
    out[s > 0] = 0.0
    return out


def _scores_with_head(df):
    name = "scores_with_head"
    s = _numeric_column(df, "Head goals per 90")
    if s is None:
        return _nan_series(df.index).rename(name)
    out = pd.Series(np.nan, index=df.index, dtype="float64", name=name)
    out[s > 0] = 1.0
    out[s == 0] = 0.0
    return out


def _pass_accuracy_logit(df):
    name = "pass_accuracy_logit"
    s = _numeric_column(df, "Accurate passes, %")
    if s is None:
        return _nan_series(df.index).rename(name)
    p = (s / 100.0).clip(lower=0.005, upper=0.995)
    logit = np.log(p / (1.0 - p))
    return logit.astype("float64").rename(name)


def derive_features(df):
    features = [
        _log10_mv_season_end(df),
        _years_past_peak(df),
        _age_career_stage(df),
        _season_unavailability_share(df),
        _no_dribble_profile(df),
        _scores_with_head(df),
        _pass_accuracy_logit(df),
    ]
    result = pd.concat(features, axis=1)
    result.index = df.index
    return result