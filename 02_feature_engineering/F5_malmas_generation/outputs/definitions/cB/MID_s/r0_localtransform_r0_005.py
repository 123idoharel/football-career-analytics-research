def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _safe_ratio(numerator, denominator):
    guarded = denominator.where(denominator > 0)
    return numerator / guarded


def _f_xa_per_key_pass(df):
    return _safe_ratio(_num(df, "xA per 90"), _num(df, "Key passes per 90"))


def _f_xg_per_shot(df):
    return _safe_ratio(_num(df, "xG per 90"), _num(df, "Shots per 90"))


def _f_log_mv_rel_tier_median(df):
    mv = _num(df, "mv_start_eur")
    log_mv = np.log1p(mv.where(mv >= 0))
    tier_median = log_mv.groupby(df["tier"]).transform("median")
    return log_mv - tier_median


def _f_minutes_per_appearance(df):
    return _safe_ratio(_num(df, "minutes"), _num(df, "matches"))


def _f_age_development_stage(df):
    age = _num(df, "age")
    conditions = [age <= 20, age < 24, age < 27]
    choices = ["U21_prospect", "emerging", "peak_entry"]
    stage = pd.Series(
        np.select(conditions, choices, default="established"),
        index=df.index,
        dtype=object,
    )
    return stage.where(age.notna())


def _f_long_term_injury_flag(df):
    days = _num(df, "inj_max_days")
    conditions = [days == 0, (days > 0) & (days < 28), days >= 28]
    choices = ["none", "short_term", "long_term"]
    flag = pd.Series(
        np.select(conditions, choices, default=None),
        index=df.index,
        dtype=object,
    )
    return flag.where(days.notna() & (days >= 0))


def _f_successful_dribbles_per_90(df):
    dribbles = _num(df, "Dribbles per 90")
    success_pct = _num(df, "Successful dribbles, %")
    return dribbles * success_pct / 100.0


def _f_fouls_drawn_to_committed_ratio(df):
    return _safe_ratio(
        _num(df, "Fouls suffered per 90"),
        _num(df, "Fouls per 90"),
    )


def derive_features(df):
    specs = [
        ("xA_per_key_pass", ["xA per 90", "Key passes per 90"], _f_xa_per_key_pass),
        ("xG_per_shot", ["xG per 90", "Shots per 90"], _f_xg_per_shot),
        ("log_mv_start_rel_tier_median", ["mv_start_eur", "tier"], _f_log_mv_rel_tier_median),
        ("minutes_per_appearance", ["minutes", "matches"], _f_minutes_per_appearance),
        ("age_development_stage", ["age"], _f_age_development_stage),
        ("long_term_injury_flag", ["inj_max_days"], _f_long_term_injury_flag),
        ("successful_dribbles_per_90", ["Dribbles per 90", "Successful dribbles, %"], _f_successful_dribbles_per_90),
        ("fouls_drawn_to_committed_ratio", ["Fouls suffered per 90", "Fouls per 90"], _f_fouls_drawn_to_committed_ratio),
    ]

    out = pd.DataFrame(index=df.index)

    for name, required, func in specs:
        if _missing_columns(df, required):
            out[name] = np.nan
            continue
        out[name] = func(df)

    return out