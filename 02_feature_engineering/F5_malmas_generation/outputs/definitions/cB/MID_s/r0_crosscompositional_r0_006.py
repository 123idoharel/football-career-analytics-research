def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _successful_progressive_passes_per_90(df):
    cols = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    ppp = _numeric(df, "Progressive passes per 90")
    acc = _numeric(df, "Accurate progressive passes, %")
    return ppp * acc / 100


def _valuation_output_gap_within_tier(df):
    cols = ["mv_start_eur", "Successful defensive actions per 90",
            "Successful attacking actions per 90", "tier", "club_tier"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    mv = _numeric(df, "mv_start_eur")
    output = (_numeric(df, "Successful attacking actions per 90")
              + _numeric(df, "Successful defensive actions per 90"))
    keys = [df["tier"], df["club_tier"]]
    tmp = pd.DataFrame({"mv": mv, "out": output}, index=df.index)
    pct_val = tmp.groupby(keys)["mv"].rank(pct=True)
    pct_out = tmp.groupby(keys)["out"].rank(pct=True)
    gap = pct_val - pct_out
    return gap.where(mv.notna())


def _finishing_over_expected_ratio(df):
    cols = ["Non-penalty goals per 90", "xG per 90"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    goals = _numeric(df, "Non-penalty goals per 90")
    xg = _numeric(df, "xG per 90")
    return goals / xg.where(xg > 0)


def _xA_per_key_pass(df):
    cols = ["xA per 90", "Key passes per 90"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    xa = _numeric(df, "xA per 90")
    kp = _numeric(df, "Key passes per 90")
    return xa / kp.where(kp > 0)


def _two_way_contribution_balance(df):
    cols = ["Successful defensive actions per 90", "Successful attacking actions per 90"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    defensive = _numeric(df, "Successful defensive actions per 90")
    attacking = _numeric(df, "Successful attacking actions per 90")
    total = (defensive + attacking).where(lambda s: s > 0)
    return defensive / total


def _in_season_valuation_growth(df):
    cols = ["mv_start_eur", "mv_end_eur"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    start = _numeric(df, "mv_start_eur")
    end = _numeric(df, "mv_end_eur")
    return end / start.where(start > 0) - 1


def _injury_adjusted_availability(df):
    cols = ["minutes", "inj_days_out"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    minutes = _numeric(df, "minutes")
    inj = _numeric(df, "inj_days_out")
    denom = (minutes + inj).where(lambda s: s > 0)
    return minutes / denom


def _successful_dribbles_per_90(df):
    cols = ["Dribbles per 90", "Successful dribbles, %", "Progressive runs per 90"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    dribbles = _numeric(df, "Dribbles per 90")
    success = _numeric(df, "Successful dribbles, %")
    return dribbles * success / 100


def _shots_per_box_touch(df):
    cols = ["Shots per 90", "Touches in box per 90"]
    if _missing_columns(df, cols):
        return _nan_series(df.index)
    shots = _numeric(df, "Shots per 90")
    touches = _numeric(df, "Touches in box per 90")
    return shots / touches.where(touches > 0)


def derive_features(df):
    features = {
        "successful_progressive_passes_per_90": _successful_progressive_passes_per_90(df),
        "valuation_output_gap_within_tier": _valuation_output_gap_within_tier(df),
        "finishing_over_expected_ratio": _finishing_over_expected_ratio(df),
        "xA_per_key_pass": _xA_per_key_pass(df),
        "two_way_contribution_balance": _two_way_contribution_balance(df),
        "in_season_valuation_growth": _in_season_valuation_growth(df),
        "injury_adjusted_availability": _injury_adjusted_availability(df),
        "successful_dribbles_per_90": _successful_dribbles_per_90(df),
        "shots_per_box_touch": _shots_per_box_touch(df),
    }
    return pd.DataFrame(features, index=df.index)