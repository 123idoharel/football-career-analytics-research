def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _log10_positive(s):
    positive = s.where(s > 0)
    out = pd.Series(np.nan, index=s.index, dtype="float64")
    valid = positive.notna()
    out.loc[valid] = np.log10(positive.loc[valid])
    return out


def _log1p_safe(s):
    valid_domain = s.where(s > -1)
    out = pd.Series(np.nan, index=s.index, dtype="float64")
    valid = valid_domain.notna()
    out.loc[valid] = np.log1p(valid_domain.loc[valid])
    return out


def _flag(s, condition):
    out = pd.Series(np.nan, index=s.index, dtype="float64")
    known = s.notna()
    out.loc[known] = condition.loc[known].astype("float64")
    return out


def derive_features(df):
    result = {}

    mv_season = _numeric_column(df, "mv_season_start_eur")
    result["log10_mv_season_start_eur"] = _log10_positive(mv_season)

    age = _numeric_column(df, "age")
    years_past = np.maximum(age - 27, 0)
    result["years_past_peak_age"] = years_past.where(age.notna())

    minutes = _numeric_column(df, "minutes")
    result["low_minutes_flag"] = _flag(minutes, minutes < 900)

    inj_max = _numeric_column(df, "inj_max_days")
    result["long_injury_flag"] = _flag(inj_max, inj_max >= 60)

    inj_out = _numeric_column(df, "inj_days_out")
    result["log1p_inj_days_out"] = _log1p_safe(inj_out)

    penalties = _numeric_column(df, "Penalties taken")
    result["penalty_taker_flag"] = _flag(penalties, penalties > 0)

    aerial = _numeric_column(df, "Aerial duels per 90")
    result["aerial_target_profile_flag"] = _flag(aerial, aerial >= 7.78)

    head_goals = _numeric_column(df, "Head goals per 90")
    result["header_threat_flag"] = _flag(head_goals, head_goals > 0)

    tier = _numeric_column(df, "tier")
    result["top_tier_flag"] = _flag(tier, tier == 1)

    mv_pre = _numeric_column(df, "mv_pre_transfer_eur")
    result["log1p_mv_pre_transfer_eur"] = _log1p_safe(mv_pre)

    return pd.DataFrame(result, index=df.index)