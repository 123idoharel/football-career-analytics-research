def _required_columns_present(df, required):
    missing = [c for c in required if c not in df.columns]
    return len(missing) == 0, missing


def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _gk_age_stage(age):
    out = pd.Series(np.nan, index=age.index, dtype="object")
    valid = age.notna()
    out[valid & (age < 24)] = "developing"
    out[valid & (age >= 24) & (age <= 31)] = "prime"
    out[valid & (age > 31)] = "veteran"
    return out


def _age_beyond_gk_prime(age):
    out = np.maximum(age - 31.0, 0.0)
    return out.where(age.notna())


def _first_choice_flag(minutes):
    out = pd.Series(np.nan, index=minutes.index, dtype="float64")
    valid = minutes.notna()
    out[valid] = (minutes[valid] >= 2700).astype("float64")
    return out


def _log_market_value(mv):
    positive = mv > 0
    out = pd.Series(np.nan, index=mv.index, dtype="float64")
    out[positive] = np.log(mv[positive])
    return out


def _has_prior_paid_transfer(count):
    out = pd.Series(np.nan, index=count.index, dtype="float64")
    out[count > 0] = 1.0
    out[count == 0] = 0.0
    return out


def _log1p_injury_days(days):
    nonneg = days >= 0
    out = pd.Series(np.nan, index=days.index, dtype="float64")
    out[nonneg] = np.log1p(days[nonneg])
    return out


def _height_band(height):
    out = pd.Series(np.nan, index=height.index, dtype="object")
    valid = height.notna()
    out[valid & (height <= 0)] = "unknown"
    out[valid & (height > 0) & (height < 185)] = "under_185"
    out[valid & (height >= 185) & (height <= 191)] = "185_to_191"
    out[valid & (height > 191)] = "over_191"
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    # age_s1 features
    ok, missing = _required_columns_present(df, ["age_s1"])
    age = _numeric_series(df, "age_s1")
    result["gk_age_stage_s1"] = _gk_age_stage(age) if ok else pd.Series(np.nan, index=df.index, dtype="object")
    result["age_beyond_gk_prime_s1"] = _age_beyond_gk_prime(age) if ok else np.nan

    # minutes_s1 features
    ok, _ = _required_columns_present(df, ["minutes_s1"])
    minutes = _numeric_series(df, "minutes_s1")
    result["first_choice_flag_s1"] = _first_choice_flag(minutes) if ok else np.nan

    # mv_season_end_eur_s1 features
    ok, _ = _required_columns_present(df, ["mv_season_end_eur_s1"])
    mv = _numeric_series(df, "mv_season_end_eur_s1")
    result["log_mv_season_end_s1"] = _log_market_value(mv) if ok else np.nan

    # tm_prior_paid_transfer_count_s1 features
    ok, _ = _required_columns_present(df, ["tm_prior_paid_transfer_count_s1"])
    count = _numeric_series(df, "tm_prior_paid_transfer_count_s1")
    result["has_prior_paid_transfer_s1"] = _has_prior_paid_transfer(count) if ok else np.nan

    # inj_days_out_s1 features
    ok, _ = _required_columns_present(df, ["inj_days_out_s1"])
    inj = _numeric_series(df, "inj_days_out_s1")
    result["log_injury_days_out_s1"] = _log1p_injury_days(inj) if ok else np.nan

    # height features
    ok, _ = _required_columns_present(df, ["height"])
    height = _numeric_series(df, "height")
    result["height_band"] = _height_band(height) if ok else pd.Series(np.nan, index=df.index, dtype="object")

    return result