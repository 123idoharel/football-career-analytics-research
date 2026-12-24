def _find_col(df, names):
    for n in names:
        if n in df.columns:
            return n
    lookup = {str(c).strip().lower(): c for c in df.columns}
    for n in names:
        key = str(n).strip().lower()
        if key in lookup:
            return lookup[key]
    return None


def _numeric_series(df, names):
    col = _find_col(df, names)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _within_context_goal_zscore(df):
    goals = _numeric_series(df, ["Goals per 90"])
    tier = _numeric_series(df, ["tier"])
    club_tier = _numeric_series(df, ["club_tier"])
    if goals is None or tier is None or club_tier is None:
        return _nan_series(df)
    work = pd.DataFrame(
        {"goals": goals, "tier": tier, "club_tier": club_tier}, index=df.index
    )

    def _zscore(s):
        std = s.std()
        if s.count() > 1 and std > 0:
            return (s - s.mean()) / std
        return pd.Series(np.nan, index=s.index, dtype="float64")

    return work.groupby(["tier", "club_tier"], dropna=False)["goals"].transform(_zscore)


def _xa_pct_rank_within_club_tier(df):
    xa = _numeric_series(df, ["xA per 90"])
    club_tier = _numeric_series(df, ["club_tier"])
    if xa is None or club_tier is None:
        return _nan_series(df)
    work = pd.DataFrame({"xa": xa, "club_tier": club_tier}, index=df.index)
    return work.groupby("club_tier", dropna=False)["xa"].transform(
        lambda s: s.rank(pct=True)
    )


def _completed_penetrative_passes_per90(df):
    pen = _numeric_series(df, ["Passes to penalty area per 90"])
    acc = _numeric_series(df, ["Accurate passes to penalty area, %"])
    if pen is None or acc is None:
        return _nan_series(df)
    return pen * acc / 100


def _successful_dribbles_per90(df):
    drib = _numeric_series(df, ["Dribbles per 90"])
    succ = _numeric_series(df, ["Successful dribbles, %"])
    if drib is None or succ is None:
        return _nan_series(df)
    return drib * succ / 100


def _progressive_carry_share(df):
    runs = _numeric_series(df, ["Progressive runs per 90"])
    passes = _numeric_series(df, ["Progressive passes per 90"])
    if runs is None or passes is None:
        return _nan_series(df)
    total = runs + passes
    return (runs / total).where(total > 0)


def _goals_per_shot_on_target_ratio(df):
    conv = _numeric_series(df, ["Goal conversion, %"])
    sot = _numeric_series(df, ["Shots on target, %"])
    if conv is None or sot is None:
        return _nan_series(df)
    return (conv / sot).where(sot > 0)


def _long_pass_share(df):
    long_p = _numeric_series(df, ["Long passes per 90"])
    passes = _numeric_series(df, ["Passes per 90"])
    if long_p is None or passes is None:
        return _nan_series(df)
    return (long_p / passes).where(passes > 0)


def _age_career_phase(df):
    age = _numeric_series(df, ["age"])
    if age is None:
        return pd.Series(pd.NA, index=df.index, dtype="object")
    return pd.cut(
        age,
        bins=[-np.inf, 22.999, 28, np.inf],
        labels=["pre_peak", "peak", "post_peak"],
    )


def _competitive_environment_rank(df):
    tier = _numeric_series(df, ["tier"])
    club_tier = _numeric_series(df, ["club_tier"])
    if tier is None or club_tier is None:
        return _nan_series(df)
    return (tier - 1) * 4 + club_tier


def generate_derived_features(df):
    specs = [
        ("within_context_goal_zscore", _within_context_goal_zscore),
        ("xA_per90_pct_rank_within_club_tier", _xa_pct_rank_within_club_tier),
        ("completed_penetrative_passes_per90", _completed_penetrative_passes_per90),
        ("successful_dribbles_per90", _successful_dribbles_per90),
        ("progressive_carry_share", _progressive_carry_share),
        ("goals_per_shot_on_target_ratio", _goals_per_shot_on_target_ratio),
        ("long_pass_share", _long_pass_share),
        ("age_career_phase", _age_career_phase),
        ("competitive_environment_rank", _competitive_environment_rank),
    ]

    out = pd.DataFrame(index=df.index)
    for name, func in specs:
        out[name] = func(df)
    return out