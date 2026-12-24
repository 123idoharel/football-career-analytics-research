def _require_columns(df, columns):
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required base columns: {missing}")


def _to_numeric_series(df, column):
    return pd.to_numeric(df[column], errors="coerce")


def _peer_centered(values, groups):
    group_mean = values.groupby(groups).transform("mean")
    return values - group_mean


def derive_features(df):
    required = [
        "xG against per 90",
        "Prevented goals per 90",
        "mv_season_start_eur",
        "Average long pass length, m",
        "Long passes per 90",
        "Shots against per 90",
        "Save rate, %",
        "age",
        "tier",
        "tier_d",
        "inj_max_days",
        "inj_days_out",
        "Accurate passes, %",
        "club_tier_d",
    ]
    _require_columns(df, required)

    out = pd.DataFrame(index=df.index)
    groups = df["club_tier_d"]

    # 1. xG against vs destination peers
    xg_against = _to_numeric_series(df, "xG against per 90")
    out["xg_against_vs_destination_peers"] = _peer_centered(xg_against, groups)

    # 2. Prevented goals vs destination peers
    prevented = _to_numeric_series(df, "Prevented goals per 90")
    out["prevented_goals_vs_destination_peers"] = _peer_centered(prevented, groups)

    # 3. Log market value vs destination peers (non-positive or missing -> NaN)
    mv = _to_numeric_series(df, "mv_season_start_eur")
    log_mv = np.log(mv.where(mv > 0))
    out["log_market_value_vs_destination_peers"] = _peer_centered(log_mv, groups)

    # 4. Long ball metres per 90
    avg_len = _to_numeric_series(df, "Average long pass length, m")
    long_passes = _to_numeric_series(df, "Long passes per 90")
    out["long_ball_metres_per_90"] = avg_len * long_passes

    # 5. Saves per 90 (save rate must be within 0-100, otherwise NaN)
    shots_against = _to_numeric_series(df, "Shots against per 90")
    save_rate = _to_numeric_series(df, "Save rate, %")
    valid_save_rate = save_rate.where((save_rate >= 0) & (save_rate <= 100))
    out["saves_per_90"] = shots_against * valid_save_rate / 100

    # 6. Young keeper step-up
    age = _to_numeric_series(df, "age")
    tier = _to_numeric_series(df, "tier")
    tier_d = _to_numeric_series(df, "tier_d")
    complete = age.notna() & tier.notna() & tier_d.notna()
    is_young = (age > 0) & (age <= 23)
    steps_up = tier_d < tier
    step_value = (tier - tier_d).where(is_young & steps_up, 0.0)
    out["young_keeper_step_up"] = step_value.where(complete)

    # 7. Single spell share of injury days
    inj_max = _to_numeric_series(df, "inj_max_days")
    inj_total = _to_numeric_series(df, "inj_days_out")
    out["single_spell_share_of_injury_days"] = inj_max / inj_total.where(inj_total > 0)

    # 8. Pass accuracy vs destination peers
    pass_acc = _to_numeric_series(df, "Accurate passes, %")
    out["pass_accuracy_vs_destination_peers"] = _peer_centered(pass_acc, groups)

    return out