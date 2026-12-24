def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    valid_denominator = denominator.where(denominator > 0)
    return numerator / valid_denominator


def _share(part, total_other):
    total = part + total_other
    return _safe_divide(part, total)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # progressive_carry_share_of_progression
    carry = _numeric_column(df, "Progressive runs per 90")
    pass_prog = _numeric_column(df, "Progressive passes per 90")
    if carry is None or pass_prog is None:
        out["progressive_carry_share_of_progression"] = _missing_series(df)
    else:
        out["progressive_carry_share_of_progression"] = _share(carry, pass_prog)

    # long_pass_share_of_passing
    long_passes = _numeric_column(df, "Long passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    if long_passes is None or passes is None:
        out["long_pass_share_of_passing"] = _missing_series(df)
    else:
        out["long_pass_share_of_passing"] = _safe_divide(long_passes, passes)

    # long_vs_short_completion_gap
    short_acc = _numeric_column(df, "Accurate short / medium passes, %")
    long_acc = _numeric_column(df, "Accurate long passes, %")
    if short_acc is None or long_acc is None:
        out["long_vs_short_completion_gap"] = _missing_series(df)
    else:
        out["long_vs_short_completion_gap"] = short_acc - long_acc

    # minutes_per_appearance
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    if minutes is None or matches is None:
        out["minutes_per_appearance"] = _missing_series(df)
    else:
        out["minutes_per_appearance"] = _safe_divide(minutes, matches)

    # defensive_share_of_all_duels
    def_duels = _numeric_column(df, "Defensive duels per 90")
    all_duels = _numeric_column(df, "Duels per 90")
    if def_duels is None or all_duels is None:
        out["defensive_share_of_all_duels"] = _missing_series(df)
    else:
        out["defensive_share_of_all_duels"] = _safe_divide(def_duels, all_duels)

    # won_defensive_duels_per_90
    def_won_pct = _numeric_column(df, "Defensive duels won, %")
    if def_duels is None or def_won_pct is None:
        out["won_defensive_duels_per_90"] = _missing_series(df)
    else:
        out["won_defensive_duels_per_90"] = def_duels * def_won_pct / 100

    # tackle_share_of_ball_winning
    slide = _numeric_column(df, "Sliding tackles per 90")
    intercept = _numeric_column(df, "Interceptions per 90")
    if slide is None or intercept is None:
        out["tackle_share_of_ball_winning"] = _missing_series(df)
    else:
        out["tackle_share_of_ball_winning"] = _share(slide, intercept)

    # no_sliding_tackle_regime_flag
    if slide is None:
        out["no_sliding_tackle_regime_flag"] = _missing_series(df)
    else:
        out["no_sliding_tackle_regime_flag"] = (
            slide.eq(0).astype("float64").where(slide.notna())
        )

    return out