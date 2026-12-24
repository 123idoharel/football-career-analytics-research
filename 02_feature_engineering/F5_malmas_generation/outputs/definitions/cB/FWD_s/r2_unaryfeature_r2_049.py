def _key(s):
    return "".join(ch for ch in str(s).lower() if ch.isalnum())


def _resolve(df, candidates):
    # Return the first actual column whose normalized key matches any candidate, else None
    keys = {}
    for c in df.columns:
        keys.setdefault(_key(c), c)
    for cand in candidates:
        k = _key(cand)
        if k in keys:
            return keys[k]
    return None


def _numeric(df, candidates):
    col = _resolve(df, candidates)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _ratio(num, den):
    # NaN where denominator is missing or not strictly positive
    return num / den.where(den > 0)


def _log_mv_z_within_tier(df):
    mv = _numeric(df, ["mv_end_eur", "mv_end (eur)", "market value end eur"])
    out = pd.Series(np.nan, index=df.index, dtype=float)

    tier_col = _resolve(df, ["tier"])
    club_col = _resolve(df, ["club_tier", "club tier"])
    if tier_col is None or club_col is None:
        return out

    log_mv = pd.Series(np.nan, index=df.index, dtype=float)
    valid = mv > 0
    log_mv[valid] = np.log(mv[valid])

    grp = log_mv.groupby([df[tier_col], df[club_col]], dropna=False)
    mean = grp.transform("mean")
    std = grp.transform("std")
    return (log_mv - mean) / std.where(std > 0)


def _final_third_entries(df):
    return _numeric(df, ["Passes to final third per 90"]) * _numeric(
        df, ["Accurate passes to final third, %"]
    ) / 100


def _log_valuation_momentum(df):
    start = _numeric(df, ["mv_start_eur", "mv_start (eur)", "market value start eur"])
    end = _numeric(df, ["mv_end_eur", "mv_end (eur)", "market value end eur"])
    res = pd.Series(np.nan, index=df.index, dtype=float)
    valid = (start > 0) & (end > 0)
    res[valid] = np.log(end[valid] / start[valid])
    return res


def _avg_injury_spell(df):
    return _ratio(
        _numeric(df, ["inj_days_out", "injury days out", "days out injury"]),
        _numeric(df, ["inj_count", "injury count", "number of injuries"]),
    )


def _minutes_share(df):
    return _ratio(
        _numeric(df, ["minutes"]),
        _numeric(df, ["matches"]) * 90,
    )


def _xg_per_shot(df):
    return _ratio(
        _numeric(df, ["xG per 90"]),
        _numeric(df, ["Shots per 90"]),
    )


def _open_play_goal_share(df):
    return _ratio(
        _numeric(df, ["Non-penalty goals per 90"]),
        _numeric(df, ["Goals per 90"]),
    )


def _deep_cross_share(df):
    return _ratio(
        _numeric(df, ["Deep completed crosses per 90", "Deep crosses completed per 90"]),
        _numeric(df, ["Crosses per 90"]),
    )


def _successful_dribbles(df):
    return _numeric(df, ["Dribbles per 90"]) * _numeric(
        df, ["Successful dribbles, %"]
    ) / 100


def _fouls_suffered_to_committed(df):
    return _ratio(
        _numeric(df, ["Fouls suffered per 90"]),
        _numeric(df, ["Fouls per 90"]),
    )


def derive_features(df):
    specs = [
        ("log_mv_end_z_within_tier_club_tier", _log_mv_z_within_tier),
        ("successful_final_third_entries_per90", _final_third_entries),
        ("log_valuation_momentum", _log_valuation_momentum),
        ("avg_injury_spell_days", _avg_injury_spell),
        ("minutes_per_available_match_share", _minutes_share),
        ("xG_per_shot", _xg_per_shot),
        ("open_play_goal_share", _open_play_goal_share),
        ("deep_cross_share", _deep_cross_share),
        ("successful_dribbles_per90", _successful_dribbles),
        ("fouls_suffered_to_committed_ratio", _fouls_suffered_to_committed),
    ]

    out = pd.DataFrame(index=df.index)
    for name, fn in specs:
        out[name] = fn(df).astype(float)
    return out