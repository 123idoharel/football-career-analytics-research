def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numerator, denominator, positive_only=True):
    if positive_only:
        denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _long_pass_reliance(df):
    return _safe_divide(
        _numeric(df, "Long passes per 90"),
        _numeric(df, "Passes per 90"),
    )


def _progressive_carry_share(df):
    runs = _numeric(df, "Progressive runs per 90")
    passes = _numeric(df, "Progressive passes per 90")
    total = runs + passes
    return _safe_divide(runs, total)


def _vertical_passes_completed_per_90(df):
    attempts = _numeric(df, "Vertical passes per 90")
    accuracy = _numeric(df, "Accurate vertical passes, %")
    return attempts * accuracy / 100


def _defensive_share_of_all_duels(df):
    return _safe_divide(
        _numeric(df, "Defensive duels per 90"),
        _numeric(df, "Duels per 90"),
    )


def _shots_blocked_share_of_defensive_actions(df):
    return _safe_divide(
        _numeric(df, "Shots blocked per 90"),
        _numeric(df, "Successful defensive actions per 90"),
    )


def _offensive_duels_won_per_90(df):
    attempts = _numeric(df, "Offensive duels per 90")
    win_rate = _numeric(df, "Offensive duels won, %")
    return attempts * win_rate / 100


def _avg_injury_spell_days(df):
    days_out = _numeric(df, "inj_days_out")
    count = _numeric(df, "inj_count")
    return days_out / (count + 1)


def _competitive_level_index(df):
    tier = _numeric(df, "tier")
    club_tier = _numeric(df, "club_tier")
    return (tier - 1) * 4 + club_tier


def derive_defender_features(df):
    feature_specs = [
        ("long_pass_reliance",
         ["Long passes per 90", "Passes per 90"],
         _long_pass_reliance),
        ("progressive_carry_share",
         ["Progressive runs per 90", "Progressive passes per 90"],
         _progressive_carry_share),
        ("vertical_passes_completed_per_90",
         ["Vertical passes per 90", "Accurate vertical passes, %"],
         _vertical_passes_completed_per_90),
        ("defensive_share_of_all_duels",
         ["Defensive duels per 90", "Duels per 90"],
         _defensive_share_of_all_duels),
        ("shots_blocked_share_of_defensive_actions",
         ["Shots blocked per 90", "Successful defensive actions per 90"],
         _shots_blocked_share_of_defensive_actions),
        ("offensive_duels_won_per_90",
         ["Offensive duels per 90", "Offensive duels won, %"],
         _offensive_duels_won_per_90),
        ("avg_injury_spell_days",
         ["inj_days_out", "inj_count"],
         _avg_injury_spell_days),
        ("competitive_level_index",
         ["tier", "club_tier"],
         _competitive_level_index),
    ]

    out = {}
    for name, required_cols, func in feature_specs:
        if not _has_columns(df, required_cols):
            continue
        out[name] = func(df).astype(float)

    return pd.DataFrame(out, index=df.index)