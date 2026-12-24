def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _assign_bands(values, upper_bounds, labels, inclusive):
    out = pd.Series(np.nan, index=values.index, dtype=object)
    valid = values.notna()
    unassigned = valid.copy()
    for ub, lab in zip(upper_bounds, labels[:-1]):
        mask = (values <= ub) if inclusive else (values < ub)
        hit = unassigned & mask
        out = out.mask(hit, lab)
        unassigned = unassigned & ~hit
    out = out.mask(unassigned, labels[-1])
    return out


def _count_flag(values, threshold):
    flag = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna()
    flag = flag.mask(valid, (values[valid] >= threshold).astype(float))
    return flag


def _tier_flag(values, positive_value, negative_values):
    flag = pd.Series(np.nan, index=values.index, dtype=float)
    flag = flag.mask(values == positive_value, 1.0)
    flag = flag.mask(values.isin(negative_values), 0.0)
    return flag


def derive_features(df):
    required = [
        "mv_start_eur", "age", "minutes", "inj_max_days", "inj_count",
        "club_tier", "tier", "Goal conversion, %",
        "Accurate passes to penalty area, %", "Successful dribbles, %",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        # Missing base columns yield NaN-valued derived features so the output
        # keeps one row per input row and the same index.
        pass

    result = {}

    # log10 of market value, positive values only
    mv = _get_numeric(df, "mv_start_eur")
    log_mv = pd.Series(np.nan, index=df.index, dtype=float)
    pos = mv.notna() & (mv > 0)
    log_mv = log_mv.mask(pos, np.log10(mv[pos]))
    result["log10_mv_start_eur"] = log_mv

    # Career stage band by age (inclusive upper bounds: <=20, <=23, <=26, else >=27)
    age = _get_numeric(df, "age")
    result["career_stage_band"] = _assign_bands(
        age, [20, 23, 26],
        ["<=20", "21-23", "24-26", ">=27"],
        inclusive=True,
    )

    # Workload role band by minutes (exclusive upper bounds)
    minutes = _get_numeric(df, "minutes")
    result["workload_role_band"] = _assign_bands(
        minutes, [900, 1800, 2700],
        ["<900", "900-1799", "1800-2699", ">=2700"],
        inclusive=False,
    )

    # Long layoff flag: longest single injury spell >= 90 days
    inj_max = _get_numeric(df, "inj_max_days")
    result["long_layoff_flag"] = _count_flag(inj_max, 90)

    # Recurrent injury flag: number of spells >= 2
    inj_cnt = _get_numeric(df, "inj_count")
    result["recurrent_injury_flag"] = _count_flag(inj_cnt, 2)

    # Top quartile club flag: club_tier == 1 vs 2-4
    club_tier = _get_numeric(df, "club_tier")
    result["top_quartile_club_flag"] = _tier_flag(club_tier, 1.0, [2.0, 3.0, 4.0])

    # Top league flag: tier == 1 vs tier == 2
    tier = _get_numeric(df, "tier")
    result["top_league_flag"] = _tier_flag(tier, 1.0, [2.0])

    # Finishing quality band (percent values, exclusive upper bounds)
    conv = _get_numeric(df, "Goal conversion, %")
    result["finishing_quality_band"] = _assign_bands(
        conv, [5, 10, 15],
        ["<5%", "5-10%", "10-15%", ">=15%"],
        inclusive=False,
    )

    # Final ball precision band (percent values)
    fb = _get_numeric(df, "Accurate passes to penalty area, %")
    result["final_ball_precision_band"] = _assign_bands(
        fb, [40, 55, 70],
        ["<40%", "40-55%", "55-70%", ">=70%"],
        inclusive=False,
    )

    # Take-on success band (percent values)
    to = _get_numeric(df, "Successful dribbles, %")
    result["take_on_success_band"] = _assign_bands(
        to, [40, 55, 70],
        ["<40%", "40-55%", "55-70%", ">=70%"],
        inclusive=False,
    )

    return pd.DataFrame(result, index=df.index)