_MISSING_BASE_MSG = "Missing required base column(s) for feature derivation: {}"


def _require_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(_MISSING_BASE_MSG.format(missing))


def _to_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def _indicator(values, threshold):
    flag = (values >= threshold).astype(float)
    return flag.where(values.notna())


def _equals_indicator(values, target):
    flag = (values == target).astype(float)
    return flag.where(values.notna())


def _age_stage(age):
    conditions = [
        age < 22,
        (age >= 22) & (age < 26),
        (age >= 26) & (age < 30),
        age >= 30,
    ]
    labels = ["developing", "establishing", "prime", "late"]
    stage = np.select(conditions, labels, default=None)
    stage = pd.Series(stage, index=age.index, dtype=object)
    stage[age.isna()] = None
    return stage


def _height_band(height):
    conditions = [
        height < 175,
        (height >= 175) & (height < 185),
        (height >= 185) & (height < 190),
        height >= 190,
    ]
    labels = ["short", "average", "tall", "very_tall"]
    band = np.select(conditions, labels, default=None)
    band = pd.Series(band, index=height.index, dtype=object)
    band[height.isna()] = None
    return band


def derive_features(df):
    required = [
        "mv_end_eur",
        "minutes",
        "age",
        "inj_days_out",
        "height",
        "Defensive duels won, %",
        "Aerial duels won, %",
        "club_tier",
        "Progressive passes per 90",
    ]
    _require_columns(df, required)

    mv = _to_numeric(df["mv_end_eur"])
    minutes = _to_numeric(df["minutes"])
    age = _to_numeric(df["age"])
    inj = _to_numeric(df["inj_days_out"])
    height = _to_numeric(df["height"])
    ground_duels = _to_numeric(df["Defensive duels won, %"])
    aerial_duels = _to_numeric(df["Aerial duels won, %"])
    club_tier = _to_numeric(df["club_tier"])
    prog_passes = _to_numeric(df["Progressive passes per 90"])

    mv_pos = mv.where(mv > 0)
    log10_mv = pd.Series(np.log10(mv_pos.astype(float)), index=df.index)

    inj_nonneg = inj.where(inj >= 0)
    log1p_inj = pd.Series(np.log1p(inj_nonneg.astype(float)), index=df.index)

    result = pd.DataFrame(
        {
            "log10_mv_end_eur": log10_mv,
            "is_everyday_starter": _indicator(minutes, 2728),
            "age_career_stage": _age_stage(age),
            "log1p_inj_days_out": log1p_inj,
            "height_band": _height_band(height),
            "is_elite_ground_defender": _indicator(ground_duels, 68.83),
            "is_elite_aerial_defender": _indicator(aerial_duels, 60.45),
            "is_top_quartile_club": _equals_indicator(club_tier, 1),
            "is_elite_ball_progressor": _indicator(prog_passes, 9.898),
        },
        index=df.index,
    )
    return result