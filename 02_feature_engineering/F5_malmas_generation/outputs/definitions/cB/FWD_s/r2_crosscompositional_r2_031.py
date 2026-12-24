def _norm(s):
    return " ".join(str(s).strip().lower().replace("%", " %").split())


def _resolve(df, name):
    if name in df.columns:
        return name
    target = _norm(name)
    for c in df.columns:
        if _norm(c) == target:
            return c
    return None


def _get(df, name):
    col = _resolve(df, name)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _all_present(df, names):
    return all(_resolve(df, n) is not None for n in names)


def _availability_adjusted_goal_involvement(df):
    names = ["xG per 90", "xA per 90", "minutes", "matches"]
    if not _all_present(df, names):
        return None
    xg, xa = _get(df, names[0]), _get(df, names[1])
    mins, matches = _get(df, names[2]), _get(df, names[3])
    valid = matches.gt(0) & xg.notna() & xa.notna() & mins.notna()
    return (xg + xa) * (mins.where(valid) / (matches.where(valid) * 90))


def _log_valuation_per_expected_involvement(df):
    names = ["mv_end_eur", "xG per 90", "xA per 90"]
    if not _all_present(df, names):
        return None
    mv = _get(df, names[0])
    v = _get(df, names[1]) + _get(df, names[2])
    cond = mv.gt(0) & v.gt(0)
    return np.log(mv.where(cond)) / v.where(cond)


def _scaled_product(df, rate_name, pct_name):
    if not _all_present(df, [rate_name, pct_name]):
        return None
    return _get(df, rate_name) * _get(df, pct_name) / 100


def _progressive_carry_share(df):
    names = ["Progressive runs per 90", "Progressive passes per 90"]
    if not _all_present(df, names):
        return None
    runs, passes = _get(df, names[0]), _get(df, names[1])
    total = runs + passes
    return runs / total.where(total.gt(0))


def _expected_involvement_z_within_tier(df):
    names = ["xG per 90", "xA per 90", "tier", "club_tier"]
    if not _all_present(df, names):
        return None
    v = _get(df, names[0]) + _get(df, names[1])
    keys = [df[_resolve(df, "tier")], df[_resolve(df, "club_tier")]]
    grp = v.groupby(keys, dropna=False)
    mean = grp.transform("mean")
    std = grp.transform("std")
    return ((v - mean) / std).where(std.gt(0))


def _valuation_momentum_with_workload(df):
    names = ["mv_start_eur", "mv_end_eur", "minutes", "matches"]
    if not _all_present(df, names):
        return None
    mv_s, mv_e = _get(df, names[0]), _get(df, names[1])
    mins, matches = _get(df, names[2]), _get(df, names[3])
    valid = mv_s.gt(0) & mv_e.gt(0) & matches.gt(0) & mins.notna()
    log_ratio = np.log(mv_e.where(valid) / mv_s.where(valid))
    workload = mins.where(valid) / (matches.where(valid) * 90)
    return log_ratio * workload


def create_derived_features(df):
    specs = [
        ("availability_adjusted_goal_involvement",
         lambda d: _availability_adjusted_goal_involvement(d)),
        ("log_valuation_per_expected_involvement",
         lambda d: _log_valuation_per_expected_involvement(d)),
        ("successful_long_passes_per90",
         lambda d: _scaled_product(d, "Long passes per 90", "Accurate long passes, %")),
        ("successful_deep_crosses_per90",
         lambda d: _scaled_product(d, "Deep completed crosses per 90", "Accurate crosses, %")),
        ("defensive_duels_won_per90",
         lambda d: _scaled_product(d, "Defensive duels per 90", "Defensive duels won, %")),
        ("successful_dribbles_per90",
         lambda d: _scaled_product(d, "Dribbles per 90", "Successful dribbles, %")),
        ("successful_penalty_area_passes_per90",
         lambda d: _scaled_product(d, "Passes to penalty area per 90",
                                   "Accurate passes to penalty area, %")),
        ("progressive_carry_share",
         lambda d: _progressive_carry_share(d)),
        ("expected_involvement_z_within_tier_club_tier",
         lambda d: _expected_involvement_z_within_tier(d)),
        ("valuation_momentum_with_workload",
         lambda d: _valuation_momentum_with_workload(d)),
    ]

    results = []
    for name, fn in specs:
        s = fn(df)
        if s is None:
            continue
        s = pd.Series(s, index=df.index, name=name).astype(float)
        results.append(s)

    if not results:
        return pd.DataFrame(index=df.index)
    return pd.concat(results, axis=1)