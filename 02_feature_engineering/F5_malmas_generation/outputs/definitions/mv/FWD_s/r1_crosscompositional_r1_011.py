def _numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _safe_div(num, den):
    den = den.where(den != 0)
    return num / den


def _group_z(values, groups):
    grp = values.groupby(groups)
    mean = grp.transform("mean")
    std = grp.transform("std")
    std = std.where(std != 0)
    return (values - mean) / std


def _feat_market_premium_vs_output_gap(df):
    mv = _numeric(df, "mv_season_end_eur")
    xg = _numeric(df, "xG per 90")
    tier = df["tier"]
    lm = np.log(mv.where(mv > 0))
    z_mv = _group_z(lm, tier)
    z_xg = _group_z(xg, tier)
    return z_mv - z_xg


def _feat_goals_per_box_touch(df):
    goals = _numeric(df, "Goals per 90")
    touches = _numeric(df, "Touches in box per 90")
    return _safe_div(goals, touches.where(touches > 0))


def _feat_successful_box_passes_per90(df):
    passes = _numeric(df, "Passes to penalty area per 90")
    acc = _numeric(df, "Accurate passes to penalty area, %")
    return passes * (acc / 100.0)


def _feat_shots_on_target_per90(df):
    shots = _numeric(df, "Shots per 90")
    sot = _numeric(df, "Shots on target, %")
    return shots * (sot / 100.0)


def _feat_carry_progression_share(df):
    runs = _numeric(df, "Progressive runs per 90")
    passes = _numeric(df, "Progressive passes per 90")
    total = runs + passes
    return _safe_div(runs, total.where(total > 0))


def _feat_attacking_actions_z_within_tier(df):
    actions = _numeric(df, "Successful attacking actions per 90")
    tier = df["tier"]
    return _group_z(actions, tier)


def _feat_pre_assist_involvement_per90(df):
    second = _numeric(df, "Second assists per 90")
    third = _numeric(df, "Third assists per 90")
    return second + third


def _feat_injury_days_per_1000_minutes(df):
    inj = _numeric(df, "inj_days_out")
    minutes = _numeric(df, "minutes")
    return _safe_div(inj, minutes.where(minutes > 0)) * 1000.0


def _feat_successful_crosses_per90(df):
    crosses = _numeric(df, "Crosses per 90")
    acc = _numeric(df, "Accurate crosses, %")
    return crosses * (acc / 100.0)


def derive_features(df):
    n = len(df)
    specs = [
        ("market_premium_vs_output_gap",
         ["mv_season_end_eur", "xG per 90", "tier"],
         _feat_market_premium_vs_output_gap),
        ("goals_per_box_touch",
         ["Goals per 90", "Touches in box per 90"],
         _feat_goals_per_box_touch),
        ("successful_box_passes_per90",
         ["Passes to penalty area per 90", "Accurate passes to penalty area, %"],
         _feat_successful_box_passes_per90),
        ("shots_on_target_per90",
         ["Shots per 90", "Shots on target, %"],
         _feat_shots_on_target_per90),
        ("carry_progression_share",
         ["Progressive runs per 90", "Progressive passes per 90"],
         _feat_carry_progression_share),
        ("attacking_actions_z_within_tier",
         ["Successful attacking actions per 90", "tier"],
         _feat_attacking_actions_z_within_tier),
        ("pre_assist_involvement_per90",
         ["Second assists per 90", "Third assists per 90"],
         _feat_pre_assist_involvement_per90),
        ("injury_days_per_1000_minutes",
         ["inj_days_out", "minutes"],
         _feat_injury_days_per_1000_minutes),
        ("successful_crosses_per90",
         ["Crosses per 90", "Accurate crosses, %"],
         _feat_successful_crosses_per90),
    ]

    out = {}
    for name, required, func in specs:
        if _all_present(df, required):
            values = func(df).to_numpy(dtype=float)
        else:
            values = np.full(n, np.nan)
        out[name] = values

    return pd.DataFrame(out, index=df.index)