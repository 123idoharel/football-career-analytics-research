def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_positive(series):
    return series.where(series > 0)


def _flag_from_condition(condition, source):
    return condition.astype("float64").where(source.notna())


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    xg_against = _numeric_column(df, "xG against per 90")
    shots_against = _numeric_column(df, "Shots against per 90")
    out["xg_against_per_shot_faced"] = xg_against / _safe_positive(shots_against)

    save_rate = _numeric_column(df, "Save rate, %")
    if "tier" in df.columns:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index)
    tier_median = save_rate.groupby(tier).transform("median")
    save_dev = save_rate - tier_median
    out["save_rate_dev_from_tier_median"] = save_dev.where(
        save_rate.notna() & tier.notna()
    )

    exits = _numeric_column(df, "Exits per 90")
    out["sweeper_regime_flag"] = _flag_from_condition(exits > 2.808, exits)

    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    out["minutes_share_of_full_matches"] = minutes / (_safe_positive(matches) * 90)

    inj_max_days = _numeric_column(df, "inj_max_days")
    out["long_injury_spell_flag"] = _flag_from_condition(
        inj_max_days >= 28, inj_max_days
    )

    short_acc = _numeric_column(df, "Accurate short / medium passes, %")
    out["short_pass_accuracy_ceiling_flag"] = _flag_from_condition(
        short_acc >= 100, short_acc
    )

    vert_per_90 = _numeric_column(df, "Vertical passes per 90")
    out["vertical_accuracy_low_volume_flag"] = _flag_from_condition(
        vert_per_90 < 1.71, vert_per_90
    )

    aerial_per_90 = _numeric_column(df, "Aerial duels per 90")
    out["aerial_win_rate_unreliable_flag"] = _flag_from_condition(
        aerial_per_90 <= 0.16, aerial_per_90
    )

    return out