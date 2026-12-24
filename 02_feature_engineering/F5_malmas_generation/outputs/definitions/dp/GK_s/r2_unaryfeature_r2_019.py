_BASE_COLUMNS = {
    "destination_club_tier_band": ["club_tier_d"],
    "destination_league_tier_band": ["tier_d"],
    "serious_injury_spell_flag": ["inj_max_days"],
    "aerial_duel_failure_rate_log": ["Aerial duels won, %"],
    "long_pass_failure_rate_log": ["Accurate long passes, %"],
    "long_pass_length_band": ["Average long pass length, m"],
    "left_footed_flag": ["foot"],
    "age_development_stage_band": ["age"],
    "sweeping_activity_band": ["Exits per 90"],
}


def _missing_base(df, cols):
    return [c for c in cols if c not in df.columns]


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(index, dtype=float):
    return pd.Series(np.nan, index=index, dtype=dtype)


def _destination_club_tier_band(df):
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if _missing_base(df, _BASE_COLUMNS["destination_club_tier_band"]):
        return out
    x = _numeric(df, "club_tier_d")
    out[x == 1] = "top_quartile"
    out[x.isin([2, 3])] = "mid_table"
    out[x == 4] = "bottom_quartile"
    return out


def _destination_league_tier_band(df):
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if _missing_base(df, _BASE_COLUMNS["destination_league_tier_band"]):
        return out
    x = _numeric(df, "tier_d")
    out[x.isin([1, 2])] = "top_flight"
    out[x.isin([3, 4, 5])] = "second_level"
    out[x.isin([6, 7, 8])] = "lower_level"
    return out


def _serious_injury_spell_flag(df):
    out = _nan_series(df.index)
    if _missing_base(df, _BASE_COLUMNS["serious_injury_spell_flag"]):
        return out
    x = _numeric(df, "inj_max_days")
    out[x >= 28] = 1.0
    out[(x >= 0) & (x < 28)] = 0.0
    return out


def _failure_rate_log(df, col):
    out = _nan_series(df.index)
    if _missing_base(df, [col]):
        return out
    x = _numeric(df, col)
    valid = x.between(0, 100)
    xv = x.where(valid)
    return np.log1p(100 - xv)


def _long_pass_length_band(df):
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if _missing_base(df, _BASE_COLUMNS["long_pass_length_band"]):
        return out
    x = _numeric(df, "Average long pass length, m")
    out[x < 48] = "short_range"
    out[(x >= 48) & (x < 54)] = "standard"
    out[x >= 54] = "long_range"
    return out


def _left_footed_flag(df):
    out = _nan_series(df.index)
    if _missing_base(df, _BASE_COLUMNS["left_footed_flag"]):
        return out
    foot = df["foot"].where(df["foot"].apply(lambda v: isinstance(v, str)))
    foot = foot.str.strip().str.lower()
    out[foot == "left"] = 1.0
    out[foot.isin(["right", "both"])] = 0.0
    return out


def _age_development_stage_band(df):
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if _missing_base(df, _BASE_COLUMNS["age_development_stage_band"]):
        return out
    x = _numeric(df, "age")
    valid = x > 0
    out[valid & (x < 23)] = "developing"
    out[valid & (x >= 23) & (x <= 30)] = "prime"
    out[valid & (x > 30)] = "experienced"
    return out


def _sweeping_activity_band(df):
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if _missing_base(df, _BASE_COLUMNS["sweeping_activity_band"]):
        return out
    x = _numeric(df, "Exits per 90")
    out[x < 1.0] = "low"
    out[(x >= 1.0) & (x <= 2.5)] = "moderate"
    out[x > 2.5] = "high"
    return out


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["destination_club_tier_band"] = _destination_club_tier_band(df)
    result["destination_league_tier_band"] = _destination_league_tier_band(df)
    result["serious_injury_spell_flag"] = _serious_injury_spell_flag(df)
    result["aerial_duel_failure_rate_log"] = _failure_rate_log(df, "Aerial duels won, %")
    result["long_pass_failure_rate_log"] = _failure_rate_log(df, "Accurate long passes, %")
    result["long_pass_length_band"] = _long_pass_length_band(df)
    result["left_footed_flag"] = _left_footed_flag(df)
    result["age_development_stage_band"] = _age_development_stage_band(df)
    result["sweeping_activity_band"] = _sweeping_activity_band(df)
    return result