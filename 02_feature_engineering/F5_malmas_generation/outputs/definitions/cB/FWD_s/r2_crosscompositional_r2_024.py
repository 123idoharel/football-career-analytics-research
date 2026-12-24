def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _feat_availability_adjusted_goal_involvement(df):
    cols = ["xG per 90", "xA per 90", "minutes", "matches"]
    if not _has_cols(df, cols):
        return None
    xg = _num(df, "xG per 90")
    xa = _num(df, "xA per 90")
    mins = _num(df, "minutes")
    matches = _num(df, "matches")
    valid = matches.gt(0) & xg.notna() & xa.notna() & mins.notna()
    involvement = (xg + xa) * (mins / (matches.where(valid) * 90))
    return involvement.where(valid)


def _feat_log_valuation_per_expected_involvement(df):
    cols = ["mv_end_eur", "xG per 90", "xA per 90"]
    if not _has_cols(df, cols):
        return None
    mv = _num(df, "mv_end_eur")
    v = _num(df, "xG per 90") + _num(df, "xA per 90")
    cond = mv.gt(0) & v.gt(0)
    return np.log(mv.where(cond)) / v.where(cond)


def _feat_scaled_product(df, rate_col, pct_col):
    if not _has_cols(df, [rate_col, pct_col]):
        return None
    return _num(df, rate_col) * _num(df, pct_col) / 100


def _feat_progressive_carry_share(df):
    cols = ["Progressive runs per 90", "Progressive passes per 90"]
    if not _has_cols(df, cols):
        return None
    runs = _num(df, "Progressive runs per 90")
    passes = _num(df, "Progressive passes per 90")
    total = runs + passes
    return runs / total.where(total.gt(0))


def _feat_expected_involvement_z_within_tier(df):
    cols = ["xG per 90", "xA per 90", "tier", "club_tier"]
    if not _has_cols(df, cols):
        return None
    v = _num(df, "xG per 90") + _num(df, "xA per 90")
    grp = v.groupby([df["tier"], df["club_tier"]], dropna=False)
    mean = grp.transform("mean")
    std = grp.transform("std")
    z = (v - mean) / std
    return z.where(std.gt(0))


def _feat_valuation_momentum_with_workload(df):
    cols = ["mv_start_eur", "mv_end_eur", "minutes", "matches"]
    if not _has_cols(df, cols):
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
    out = {}

    feature_builders = {
        "availability_adjusted_goal_involvement": lambda d: _feat_availability_adjusted_goal_involvement(d),
        "log_valuation_per_expected_involvement": lambda d: _feat_log_valuation_per_expected_involvement(d),
        "successful_long_passes_per90": lambda d: _feat_scaled_product(d, "Long passes per 90", "Accurate long passes, %"),
        "successful_deep_crosses_per90": lambda d: _feat_scaled_product(d, "Deep completed crosses per 90", "Accurate crosses, %"),
        "defensive_duels_won_per90": lambda d: _feat_scaled_product(d, "Defensive duels per 90", "Defensive duels won, %"),
        "successful_dribbles_per90": lambda d: _feat_scaled_product(d, "Dribbles per 90", "Successful dribbles, %"),
        "successful_penalty_area_passes_per90": lambda d: _feat_scaled_product(d, "Passes to penalty area per 90", "Accurate passes to penalty area, %"),
        "progressive_carry_share": lambda d: _feat_progressive_carry_share(d),
        "expected_involvement_z_within_tier_club_tier": lambda d: _feat_expected_involvement_z_within_tier(d),
        "valuation_momentum_with_workload": lambda d: _feat_valuation_momentum_with_workload(d),
    }

    for name, builder in feature_builders.items():
        series = builder(df)
        if series is not None:
            out[name] = pd.Series(series, index=df.index).astype(float)

    if not out:
        return pd.DataFrame(index=df.index)
    return pd.DataFrame(out, index=df.index)