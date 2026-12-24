def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _group_transform(df, group_col, value_col, how):
    return df.groupby(group_col)[value_col].transform(how)


def _save_rate_dev_from_club_tier_mean(df):
    col = "Save rate, %"
    values = _num(df, col)
    peer_mean = values.groupby(df["club_tier"]).transform("mean")
    return (values - peer_mean).where(values.notna())


def _prevented_goals_per_xg_against(df):
    prevented = _num(df, "Prevented goals per 90")
    xg_against = _num(df, "xG against per 90")
    return _safe_divide(prevented, xg_against)


def _mv_end_ratio_to_tier_median(df):
    mv_end = _num(df, "mv_end_eur")
    tier_median = mv_end.groupby(df["tier"]).transform("median")
    return _safe_divide(mv_end, tier_median)


def _in_season_valuation_growth(df):
    mv_start = _num(df, "mv_start_eur")
    mv_end = _num(df, "mv_end_eur")
    return _safe_divide(mv_end - mv_start, mv_start)


def _exits_dev_from_club_tier_mean(df):
    col = "Exits per 90"
    values = _num(df, col)
    peer_mean = values.groupby(df["club_tier"]).transform("mean")
    return (values - peer_mean).where(values.notna())


def _shots_against_z_within_tier(df):
    col = "Shots against per 90"
    values = _num(df, col)
    grouped = values.groupby(df["tier"])
    peer_mean = grouped.transform("mean")
    peer_std = grouped.transform("std")
    return _safe_divide(values - peer_mean, peer_std)


def _long_pass_accuracy_dev_from_club_tier_mean(df):
    col = "Accurate long passes, %"
    values = _num(df, col)
    peer_mean = values.groupby(df["club_tier"]).transform("mean")
    return (values - peer_mean).where(values.notna())


def _avg_injury_spell_days(df):
    days_out = _num(df, "inj_days_out")
    inj_count = _num(df, "inj_count")
    return _safe_divide(days_out, inj_count)


def build_derived_features(df):
    specs = [
        (
            "save_rate_dev_from_club_tier_mean",
            ["club_tier", "Save rate, %"],
            _save_rate_dev_from_club_tier_mean,
        ),
        (
            "prevented_goals_per_xg_against",
            ["Prevented goals per 90", "xG against per 90"],
            _prevented_goals_per_xg_against,
        ),
        (
            "mv_end_ratio_to_tier_median",
            ["tier", "mv_end_eur"],
            _mv_end_ratio_to_tier_median,
        ),
        (
            "in_season_valuation_growth",
            ["mv_start_eur", "mv_end_eur"],
            _in_season_valuation_growth,
        ),
        (
            "exits_dev_from_club_tier_mean",
            ["club_tier", "Exits per 90"],
            _exits_dev_from_club_tier_mean,
        ),
        (
            "shots_against_z_within_tier",
            ["tier", "Shots against per 90"],
            _shots_against_z_within_tier,
        ),
        (
            "long_pass_accuracy_dev_from_club_tier_mean",
            ["club_tier", "Accurate long passes, %"],
            _long_pass_accuracy_dev_from_club_tier_mean,
        ),
        (
            "avg_injury_spell_days",
            ["inj_days_out", "inj_count"],
            _avg_injury_spell_days,
        ),
    ]

    derived = {}
    for name, required_cols, builder in specs:
        if not all(col in df.columns for col in required_cols):
            continue
        derived[name] = builder(df)

    return pd.DataFrame(derived, index=df.index)