def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _group_mean_of_column(values, group_keys):
    tmp = pd.DataFrame({"v": values, "g": group_keys}, index=values.index)
    return tmp.groupby("g", dropna=True)["v"].transform("mean")


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # save_rate_vs_club_tier_mean
    save_rate = _numeric_series(df, "Save rate, %")
    if "club_tier" in df.columns:
        club_tier = df["club_tier"]
    else:
        club_tier = pd.Series(np.nan, index=df.index, dtype=object)
    tier_mean_save = _group_mean_of_column(save_rate, club_tier)
    out["save_rate_vs_club_tier_mean"] = save_rate - tier_mean_save

    # prevented_goals_per_shot_faced
    prevented = _numeric_series(df, "Prevented goals per 90")
    shots_against = _numeric_series(df, "Shots against per 90")
    shots_denom = shots_against.where(shots_against > 0)
    out["prevented_goals_per_shot_faced"] = prevented / shots_denom

    # log_valuation_vs_tier_mean
    mv = _numeric_series(df, "mv_season_start_eur")
    mv_positive = mv.where(mv > 0)
    log_mv = np.log(mv_positive)
    if "tier" in df.columns:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index, dtype=object)
    tier_mean_log = _group_mean_of_column(log_mv, tier)
    out["log_valuation_vs_tier_mean"] = log_mv - tier_mean_log

    # saves_per_90
    out["saves_per_90"] = shots_against * save_rate / 100.0

    # exits_per_shot_faced
    exits = _numeric_series(df, "Exits per 90")
    out["exits_per_shot_faced"] = exits / shots_denom

    # aerial_duels_won_per_90
    aerial_per_90 = _numeric_series(df, "Aerial duels per 90")
    aerial_won_pct = _numeric_series(df, "Aerial duels won, %")
    out["aerial_duels_won_per_90"] = aerial_per_90 * aerial_won_pct / 100.0

    # age_career_stage_band
    age = _numeric_series(df, "age")
    valid_age = age.notna() & (age > 0)
    conditions = [
        valid_age & (age < 24),
        valid_age & (age >= 24) & (age <= 31),
        valid_age & (age >= 32),
    ]
    choices = ["developing", "prime", "veteran"]
    band = np.select(conditions, choices, default=None)
    out["age_career_stage_band"] = pd.Series(band, index=df.index, dtype=object)

    # height_cm_valid
    height = _numeric_series(df, "height")
    out["height_cm_valid"] = height.where(height > 0)

    return out