def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _ratio(num, den):
    # NaN where denominator is missing or not strictly positive
    return num / den.where(den > 0)


def _log_mv_z_within_tier(df):
    mv = _numeric(df, "mv_end_eur")
    log_mv = pd.Series(np.nan, index=df.index, dtype=float)
    valid = mv > 0
    log_mv[valid] = np.log(mv[valid])
    grp = log_mv.groupby([df["tier"], df["club_tier"]], dropna=False)
    mean = grp.transform("mean")
    std = grp.transform("std")
    return (log_mv - mean) / std.where(std > 0)


def _final_third_entries(df):
    return _numeric(df, "Passes to final third per 90") * _numeric(
        df, "Accurate passes to final third, %"
    ) / 100


def _log_valuation_momentum(df):
    start = _numeric(df, "mv_start_eur")
    end = _numeric(df, "mv_end_eur")
    res = pd.Series(np.nan, index=df.index, dtype=float)
    valid = (start > 0) & (end > 0)
    res[valid] = np.log(end[valid] / start[valid])
    return res


def _avg_injury_spell(df):
    return _ratio(_numeric(df, "inj_days_out"), _numeric(df, "inj_count"))


def _minutes_share(df):
    return _ratio(_numeric(df, "minutes"), _numeric(df, "matches") * 90)


def _xg_per_shot(df):
    return _ratio(_numeric(df, "xG per 90"), _numeric(df, "Shots per 90"))


def _open_play_goal_share(df):
    return _ratio(
        _numeric(df, "Non-penalty goals per 90"), _numeric(df, "Goals per 90")
    )


def _deep_cross_share(df):
    return _ratio(
        _numeric(df, "Deep completed crosses per 90"),
        _numeric(df, "Crosses per 90"),
    )


def _successful_dribbles(df):
    return _numeric(df, "Dribbles per 90") * _numeric(
        df, "Successful dribbles, %"
    ) / 100


def _fouls_suffered_to_committed(df):
    return _ratio(
        _numeric(df, "Fouls suffered per 90"), _numeric(df, "Fouls per 90")
    )


def derive_features(df):
    specs = [
        (
            "log_mv_end_z_within_tier_club_tier",
            ["mv_end_eur", "tier", "club_tier"],
            _log_mv_z_within_tier,
        ),
        (
            "successful_final_third_entries_per90",
            ["Passes to final third per 90", "Accurate passes to final third, %"],
            _final_third_entries,
        ),
        (
            "log_valuation_momentum",
            ["mv_start_eur", "mv_end_eur"],
            _log_valuation_momentum,
        ),
        (
            "avg_injury_spell_days",
            ["inj_days_out", "inj_count"],
            _avg_injury_spell,
        ),
        (
            "minutes_per_available_match_share",
            ["minutes", "matches"],
            _minutes_share,
        ),
        (
            "xG_per_shot",
            ["xG per 90", "Shots per 90"],
            _xg_per_shot,
        ),
        (
            "open_play_goal_share",
            ["Goals per 90", "Non-penalty goals per 90"],
            _open_play_goal_share,
        ),
        (
            "deep_cross_share",
            ["Crosses per 90", "Deep completed crosses per 90"],
            _deep_cross_share,
        ),
        (
            "successful_dribbles_per90",
            ["Dribbles per 90", "Successful dribbles, %"],
            _successful_dribbles,
        ),
        (
            "fouls_suffered_to_committed_ratio",
            ["Fouls suffered per 90", "Fouls per 90"],
            _fouls_suffered_to_committed,
        ),
    ]

    out = pd.DataFrame(index=df.index)
    for name, required, fn in specs:
        if _has_cols(df, required):
            out[name] = fn(df).astype(float)
        else:
            out[name] = np.nan
    return out