def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _within_context_goal_zscore(df):
    goals = _numeric_col(df, "Goals per 90")
    tier = _numeric_col(df, "tier")
    club_tier = _numeric_col(df, "club_tier")
    work = pd.DataFrame(
        {"goals": goals, "tier": tier, "club_tier": club_tier},
        index=df.index,
    )

    def _zscore(s):
        std = s.std()
        if s.count() > 1 and std > 0:
            return (s - s.mean()) / std
        return pd.Series(np.nan, index=s.index)

    return work.groupby(["tier", "club_tier"], dropna=False)["goals"].transform(_zscore)


def _xa_per90_pct_rank_within_club_tier(df):
    xa = _numeric_col(df, "xA per 90")
    club_tier = _numeric_col(df, "club_tier")
    work = pd.DataFrame({"xa": xa, "club_tier": club_tier}, index=df.index)
    return work.groupby("club_tier", dropna=False)["xa"].transform(
        lambda s: s.rank(pct=True)
    )


def _completed_penetrative_passes_per90(df):
    pen = _numeric_col(df, "Passes to penalty area per 90")
    acc = _numeric_col(df, "Accurate passes to penalty area, %")
    return pen * acc / 100


def _successful_dribbles_per90(df):
    drib = _numeric_col(df, "Dribbles per 90")
    succ = _numeric_col(df, "Successful dribbles, %")
    return drib * succ / 100


def _progressive_carry_share(df):
    runs = _numeric_col(df, "Progressive runs per 90")
    passes = _numeric_col(df, "Progressive passes per 90")
    total = runs + passes
    result = runs / total
    return result.where(total > 0)


def _goals_per_shot_on_target_ratio(df):
    conv = _numeric_col(df, "Goal conversion, %")
    sot = _numeric_col(df, "Shots on target, %")
    result = conv / sot
    return result.where(sot > 0)


def _long_pass_share(df):
    long_p = _numeric_col(df, "Long passes per 90")
    passes = _numeric_col(df, "Passes per 90")
    result = long_p / passes
    return result.where(passes > 0)


def _age_career_phase(df):
    age = _numeric_col(df, "age")
    return pd.cut(
        age,
        bins=[-np.inf, 22.999, 28, np.inf],
        labels=["pre_peak", "peak", "post_peak"],
    )


def _competitive_environment_rank(df):
    tier = _numeric_col(df, "tier")
    club_tier = _numeric_col(df, "club_tier")
    return (tier - 1) * 4 + club_tier


def generate_derived_features(df):
    specs = [
        (["Goals per 90", "tier", "club_tier"], "within_context_goal_zscore", _within_context_goal_zscore),
        (["xA per 90", "club_tier"], "xA_per90_pct_rank_within_club_tier", _xa_per90_pct_rank_within_club_tier),
        (["Passes to penalty area per 90", "Accurate passes to penalty area, %"], "completed_penetrative_passes_per90", _completed_penetrative_passes_per90),
        (["Dribbles per 90", "Successful dribbles, %"], "successful_dribbles_per90", _successful_dribbles_per90),
        (["Progressive runs per 90", "Progressive passes per 90"], "progressive_carry_share", _progressive_carry_share),
        (["Goal conversion, %", "Shots on target, %"], "goals_per_shot_on_target_ratio", _goals_per_shot_on_target_ratio),
        (["Long passes per 90", "Passes per 90"], "long_pass_share", _long_pass_share),
        (["age"], "age_career_phase", _age_career_phase),
        (["tier", "club_tier"], "competitive_environment_rank", _competitive_environment_rank),
    ]

    out = pd.DataFrame(index=df.index)
    for base_cols, name, func in specs:
        if not _has_columns(df, base_cols):
            continue
        out[name] = func(df)
    return out