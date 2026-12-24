def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _availability_adjusted_goal_involvement(df):
    if not _has_cols(df, ["xG per 90", "xA per 90", "minutes", "matches"]):
        return None
    xg = _num(df, "xG per 90")
    xa = _num(df, "xA per 90")
    mins = _num(df, "minutes")
    matches = _num(df, "matches")
    valid = matches.gt(0) & xg.notna() & xa.notna() & mins.notna()
    return (xg + xa) * (mins / (matches.where(valid) * 90)).where(valid)


def _log_valuation_per_expected_involvement(df):
    if not _has_cols(df, ["mv_end_eur", "xG per 90", "xA per 90"]):
        return None
    mv = _num(df, "mv_end_eur")
    v = _num(df, "xG per 90") + _num(df, "xA per 90")
    cond = mv.gt(0) & v.gt(0)
    return np.log(mv.where(cond)) / v.where(cond)


def _scaled_product(df, rate_col, pct_col):
    if not _has_cols(df, [rate_col, pct_col]):
        return None
    return _num(df, rate_col) * _num(df, pct_col) / 100


def _progressive_carry_share(df):
    if not _has_cols(df, ["Progressive runs per 90", "Progressive passes per 90"]):
        return None
    runs = _num(df, "Progressive runs per 90")
    passes = _num(df, "Progressive passes per 90")
    total = runs + passes
    return runs / total.where(total.gt(0))


def _expected_involvement_z_within_tier(df):
    if not _has_cols(df, ["xG per 90", "xA per 90", "tier", "club_tier"]):
        return None
    v = _num(df, "xG per 90") + _num(df, "xA per 90")
    grp = v.groupby([df["tier"], df["club_tier"]], dropna=False)
    mean = grp.transform("mean")
    std = grp.transform("std")
    return ((v - mean) / std).where(std.gt(0))


def _valuation_momentum_with_workload(df):
    if not _has_cols(df, ["mv_start_eur", "mv_end_eur", "minutes", "matches"]):
        return None
    mv_s = _num(df, "mv_start_eur")
    mv_e = _num(df, "mv_end_eur")
    mins = _num(df, "minutes")
    matches = _num(df, "matches")
    valid = mv_s.gt(0) & mv_e.gt(0) & matches.gt(0) & mins.notna()
    log_ratio = np.log(mv_e.where(valid) / mv_s.where(valid))
    workload = mins.where(valid) / (matches.where(valid) * 90)
    return log_ratio * workload


def create_derived_features(df):
    results = []

    series_list = [
        (_availability_adjusted_goal_involvement(df)),
        (_log_valuation_per_expected_involvement(df)),
        (_scaled_product(df, "Long passes per 90", "Accurate long passes, %")),
        (_scaled_product(df, "Deep completed crosses per 90", "Accurate crosses, %")),
        (_scaled_product(df, "Defensive duels per 90", "Defensive duels won, %")),
        (_scaled_product(df, "Dribbles per 90", "Successful dribbles, %")),
        (_scaled_product(df, "Passes to penalty area per 90", "Accurate passes to penalty area, %")),
        (_progressive_carry_share(df)),
        (_expected_involvement_z_within_tier(df)),
        (_valuation_momentum_with_workload(df)),
    ]

    names = [
        "availability_adjusted_goal_involvement",
        "log_valuation_per_expected_involvement",
        "successful_long_passes_per90",
        "successful_deep_crosses_per90",
        "defensive_duels_won_per90",
        "successful_dribbles_per90",
        "successful_penalty_area_passes_per90",
        "progressive_carry_share",
        "expected_involvement_z_within_tier_club_tier",
        "valuation_momentum_with_workload",
    ]

    for name, s in zip(names, series_list):
        if s is not None:
            results.append(pd.Series(s, index=df.index, name=name).astype(float))

    if not results:
        return pd.DataFrame(index=df.index)
    return pd.concat(results, axis=1)