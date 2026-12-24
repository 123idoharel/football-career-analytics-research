def _numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_column_series(index, name):
    return pd.Series(np.nan, index=index, name=name, dtype="float64")


def _age_prime_distance_sq(df):
    name = "age_prime_distance_sq"
    age = _numeric_series(df, "age")
    if age is None:
        return _missing_column_series(df.index, name)
    return ((age - 27.0) ** 2).astype("float64").rename(name)


def _log_mv_season_start(df):
    name = "log_mv_season_start"
    mv = _numeric_series(df, "mv_season_start_eur")
    if mv is None:
        return _missing_column_series(df.index, name)
    out = pd.Series(np.nan, index=df.index, dtype="float64", name=name)
    mask = mv.notna() & (mv > 0)
    out.loc[mask] = np.log(mv.loc[mask].astype("float64"))
    return out


def _full_season_starter_flag(df):
    name = "full_season_starter_flag"
    minutes = _numeric_series(df, "minutes")
    if minutes is None:
        return _missing_column_series(df.index, name)
    out = (minutes >= 2430).astype("float64")
    out[minutes.isna()] = np.nan
    return out.rename(name)


def _shot_stopping_overperformer_flag(df):
    name = "shot_stopping_overperformer_flag"
    col = "Prevented goals per 90"
    pg = _numeric_series(df, col)
    if pg is None:
        return _missing_column_series(df.index, name)
    out = (pg > 0).astype("float64")
    out[pg.isna()] = np.nan
    return out.rename(name)


def _height_cm_valid(df):
    name = "height_cm_valid"
    height = _numeric_series(df, "height")
    if height is None:
        return _missing_column_series(df.index, name)
    out = height.astype("float64").where(height != 0, np.nan)
    return out.rename(name)


def _top_tier_league_flag(df):
    name = "top_tier_league_flag"
    tier = _numeric_series(df, "tier")
    if tier is None:
        return _missing_column_series(df.index, name)
    out = (tier == 1).astype("float64")
    out[tier.isna()] = np.nan
    return out.rename(name)


def _elite_club_flag(df):
    name = "elite_club_flag"
    club_tier = _numeric_series(df, "club_tier")
    if club_tier is None:
        return _missing_column_series(df.index, name)
    out = (club_tier == 1).astype("float64")
    out[club_tier.isna()] = np.nan
    return out.rename(name)


def _log1p_injury_days_out(df):
    name = "log1p_injury_days_out"
    days = _numeric_series(df, "inj_days_out")
    if days is None:
        return _missing_column_series(df.index, name)
    out = pd.Series(np.nan, index=df.index, dtype="float64", name=name)
    mask = days.notna() & (days > -1)
    out.loc[mask] = np.log1p(days.loc[mask].astype("float64"))
    return out


def derive_goalkeeper_features(df):
    feature_builders = [
        _age_prime_distance_sq,
        _log_mv_season_start,
        _full_season_starter_flag,
        _shot_stopping_overperformer_flag,
        _height_cm_valid,
        _top_tier_league_flag,
        _elite_club_flag,
        _log1p_injury_days_out,
    ]
    columns = [builder(df) for builder in feature_builders]
    result = pd.concat(columns, axis=1)
    result.index = df.index
    return result