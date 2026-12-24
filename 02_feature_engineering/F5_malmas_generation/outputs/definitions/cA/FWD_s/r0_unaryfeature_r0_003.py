def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _flag(source, condition):
    return condition.astype(float).where(source.notna())


def _log10_positive(source):
    return np.log10(source.where(source > 0))


def _log1p_nonneg(source):
    return np.log1p(source.where(source >= 0))


def _age_stage(source):
    age_int = np.floor(source)
    stage = pd.Series(np.nan, index=source.index, dtype=float)
    stage = stage.mask(age_int <= 21, 1.0)
    stage = stage.mask((age_int >= 22) & (age_int <= 24), 2.0)
    stage = stage.mask((age_int >= 25) & (age_int <= 28), 3.0)
    stage = stage.mask(age_int >= 29, 4.0)
    return stage


def derive_features(df):
    required_columns = [
        "mv_start_eur",
        "mv_end_eur",
        "Penalties taken",
        "minutes",
        "inj_max_days",
        "inj_days_out",
        "age",
        "tier",
        "height",
        "club_tier",
    ]

    missing_columns = [c for c in required_columns if c not in df.columns]
    # Missing base columns yield NaN-valued derived features rather than errors.
    _ = missing_columns

    mv_start = _get_numeric(df, "mv_start_eur")
    mv_end = _get_numeric(df, "mv_end_eur")
    penalties = _get_numeric(df, "Penalties taken")
    minutes = _get_numeric(df, "minutes")
    inj_max = _get_numeric(df, "inj_max_days")
    inj_out = _get_numeric(df, "inj_days_out")
    age = _get_numeric(df, "age")
    tier = _get_numeric(df, "tier")
    height = _get_numeric(df, "height")
    club_tier = _get_numeric(df, "club_tier")

    features = pd.DataFrame(index=df.index)

    features["log10_mv_start_eur"] = _log10_positive(mv_start)
    features["log10_mv_end_eur"] = _log10_positive(mv_end)
    features["is_designated_penalty_taker"] = _flag(penalties, penalties >= 1)
    features["is_low_minutes_sample"] = _flag(minutes, minutes < 900)
    features["has_long_term_injury"] = _flag(inj_max, inj_max >= 28)
    features["log1p_inj_days_out"] = _log1p_nonneg(inj_out)
    features["age_development_stage"] = _age_stage(age)
    features["is_top_tier_league"] = _flag(tier, tier == 1)
    features["is_tall_forward"] = _flag(height, height >= 185)
    features["is_top_quartile_club"] = _flag(club_tier, club_tier == 1)

    return features