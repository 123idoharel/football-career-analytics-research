def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _get_keys(df, col):
    if col not in df.columns:
        return None
    return df[col]


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _group_zscore(values, keys):
    g = values.groupby(keys)
    mean = g.transform("mean")
    std = g.transform("std")
    z = (values - mean) / std
    return z.where(std > 0)


def _group_center(values, keys):
    g = values.groupby(keys)
    return values - g.transform("mean")


def _safe_ratio(num, den):
    return num / den.where(den > 0)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # smart_pass_zscore_within_tier
    tier = _get_keys(df, "tier")
    smart = _get_numeric(df, "Smart passes per 90")
    if tier is not None and smart is not None:
        out["smart_pass_zscore_within_tier"] = _group_zscore(smart, tier)
    else:
        out["smart_pass_zscore_within_tier"] = _nan_series(df.index)

    # progressive_pass_accuracy_vs_club_tier
    club_tier = _get_keys(df, "club_tier")
    prog_acc = _get_numeric(df, "Accurate progressive passes, %")
    if club_tier is not None and prog_acc is not None:
        out["progressive_pass_accuracy_vs_club_tier"] = _group_center(prog_acc, club_tier)
    else:
        out["progressive_pass_accuracy_vs_club_tier"] = _nan_series(df.index)

    # valuation_trajectory_vs_tier
    mv_start = _get_numeric(df, "mv_start_eur")
    mv_end = _get_numeric(df, "mv_end_eur")
    if tier is not None and mv_start is not None and mv_end is not None:
        valid = (mv_start > 0) & (mv_end > 0)
        ratio = (mv_end / mv_start.where(valid)).where(valid)
        lr = np.log(ratio)
        tier_median = lr.groupby(tier).transform("median")
        out["valuation_trajectory_vs_tier"] = lr - tier_median
    else:
        out["valuation_trajectory_vs_tier"] = _nan_series(df.index)

    # expected_assist_quality_zscore_within_tier
    xa = _get_numeric(df, "xA per 90")
    if tier is not None and xa is not None:
        out["expected_assist_quality_zscore_within_tier"] = _group_zscore(xa, tier)
    else:
        out["expected_assist_quality_zscore_within_tier"] = _nan_series(df.index)

    # age_relative_to_tier
    age = _get_numeric(df, "age")
    if tier is not None and age is not None:
        out["age_relative_to_tier"] = _group_center(age, tier)
    else:
        out["age_relative_to_tier"] = _nan_series(df.index)

    # injury_burden_zscore_within_club_tier
    inj = _get_numeric(df, "inj_days_out")
    if club_tier is not None and inj is not None:
        out["injury_burden_zscore_within_club_tier"] = _group_zscore(inj, club_tier)
    else:
        out["injury_burden_zscore_within_club_tier"] = _nan_series(df.index)

    # minutes_per_appearance
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    if minutes is not None and matches is not None:
        out["minutes_per_appearance"] = _safe_ratio(minutes, matches)
    else:
        out["minutes_per_appearance"] = _nan_series(df.index)

    # defensive_duel_win_rate_vs_tier
    def_duel = _get_numeric(df, "Defensive duels won, %")
    if tier is not None and def_duel is not None:
        out["defensive_duel_win_rate_vs_tier"] = _group_center(def_duel, tier)
    else:
        out["defensive_duel_win_rate_vs_tier"] = _nan_series(df.index)

    # progressive_pass_share
    prog_p90 = _get_numeric(df, "Progressive passes per 90")
    pass_p90 = _get_numeric(df, "Passes per 90")
    if prog_p90 is not None and pass_p90 is not None:
        out["progressive_pass_share"] = _safe_ratio(prog_p90, pass_p90)
    else:
        out["progressive_pass_share"] = _nan_series(df.index)

    # offensive_duel_win_rate_vs_tier
    off_duel = _get_numeric(df, "Offensive duels won, %")
    if tier is not None and off_duel is not None:
        out["offensive_duel_win_rate_vs_tier"] = _group_center(off_duel, tier)
    else:
        out["offensive_duel_win_rate_vs_tier"] = _nan_series(df.index)

    return out