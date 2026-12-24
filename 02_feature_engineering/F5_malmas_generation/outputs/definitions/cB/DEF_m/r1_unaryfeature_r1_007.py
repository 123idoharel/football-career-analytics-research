def _numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _career_mean(df, prefix, slots=range(1, 6)):
    cols = [f"{prefix}_s{k}" for k in slots]
    existing = [c for c in cols if c in df.columns]
    if not existing:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    numeric = pd.DataFrame(
        {c: pd.to_numeric(df[c], errors="coerce") for c in existing},
        index=df.index,
    )
    return numeric.mean(axis=1, skipna=True)


def _log_positive(series):
    out = pd.Series(np.nan, index=series.index, dtype="float64")
    valid = series.notna() & (series > 0)
    out.loc[valid] = np.log(series.loc[valid].astype("float64"))
    return out


def _log1p_nonneg(series):
    out = pd.Series(np.nan, index=series.index, dtype="float64")
    valid = series.notna() & (series >= 0)
    out.loc[valid] = np.log1p(series.loc[valid].astype("float64"))
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    result["defensive_actions_career_mean"] = _career_mean(
        df, "Successful defensive actions per 90"
    )

    result["shots_blocked_career_mean"] = _career_mean(
        df, "Shots blocked per 90"
    )

    result["fouls_committed_career_mean"] = _career_mean(
        df, "Fouls per 90"
    )

    mv = _numeric_series(df, "mv_start_eur_s1")
    if mv is not None:
        result["log_market_value_start_s1"] = _log_positive(mv)
    else:
        result["log_market_value_start_s1"] = np.nan

    age = _numeric_series(df, "age_s1")
    if age is not None:
        result["age_distance_from_peak_s1"] = (age - 27).abs().where(age.notna())
    else:
        result["age_distance_from_peak_s1"] = np.nan

    tier = _numeric_series(df, "club_tier_s1")
    if tier is not None:
        result["club_standing_score_s1"] = (5 - tier).where(tier.notna())
    else:
        result["club_standing_score_s1"] = np.nan

    inj = _numeric_series(df, "inj_max_days_s1")
    if inj is not None:
        result["longest_injury_log_days_s1"] = _log1p_nonneg(inj)
    else:
        result["longest_injury_log_days_s1"] = np.nan

    return result