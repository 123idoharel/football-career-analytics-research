def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _binary_flag(values, condition):
    flag = pd.Series(condition, index=values.index).astype(float)
    return flag.where(values.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # log10_mv_season_end: null where value is null or non-positive
    mv = _numeric_column(df, "mv_season_end_eur")
    out["log10_mv_season_end"] = np.log10(mv.where(mv > 0))

    # age_career_stage: age bands, null stays null
    age = _numeric_column(df, "age")
    age_conditions = [age <= 21, age <= 24, age <= 28, age <= 31]
    age_choices = ["youth", "developing", "prime", "late_prime"]
    age_band = pd.Series(
        np.select(age_conditions, age_choices, default="veteran"),
        index=df.index,
        dtype=object,
    )
    out["age_career_stage"] = age_band.where(age.notna())

    # low_minutes_flag: 1 if minutes < 900
    minutes = _numeric_column(df, "minutes")
    out["low_minutes_flag"] = _binary_flag(minutes, minutes < 900)

    # height_cm_clean: height where > 0, otherwise null
    height = _numeric_column(df, "height")
    out["height_cm_clean"] = height.where(height > 0)

    # long_injury_season_flag: 1 if inj_max_days >= 60
    inj_max = _numeric_column(df, "inj_max_days")
    out["long_injury_season_flag"] = _binary_flag(inj_max, inj_max >= 60)

    # top_tier_league_flag: 1 if tier == 1
    tier = _numeric_column(df, "tier")
    out["top_tier_league_flag"] = _binary_flag(tier, tier == 1)

    # top_quartile_club_flag: 1 if club_tier == 1
    club_tier = _numeric_column(df, "club_tier")
    out["top_quartile_club_flag"] = _binary_flag(club_tier, club_tier == 1)

    # recurrent_injury_flag: 1 if inj_count >= 2
    inj_count = _numeric_column(df, "inj_count")
    out["recurrent_injury_flag"] = _binary_flag(inj_count, inj_count >= 2)

    # card_prone_defender_flag: 1 if Yellow cards per 90 >= 0.3
    yellow = _numeric_column(df, "Yellow cards per 90")
    out["card_prone_defender_flag"] = _binary_flag(yellow, yellow >= 0.3)

    return out