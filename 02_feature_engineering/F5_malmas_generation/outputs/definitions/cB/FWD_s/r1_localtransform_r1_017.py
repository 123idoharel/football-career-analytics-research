def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _missing_cols(df, cols):
    return [c for c in cols if c not in df.columns]


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _creator_share_of_expected_involvement(df):
    req = ["xA per 90", "xG per 90"]
    if _missing_cols(df, req):
        return _nan_series(df)
    xa = _numeric(df, "xA per 90")
    xg = _numeric(df, "xG per 90")
    total = xg + xa
    valid = xa.notna() & xg.notna() & (total > 0)
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out[valid] = xa[valid] / total[valid]
    return out


def _shots_on_target_per90(df):
    req = ["Shots per 90", "Shots on target, %"]
    if _missing_cols(df, req):
        return _nan_series(df)
    shots = _numeric(df, "Shots per 90")
    pct = _numeric(df, "Shots on target, %")
    return shots * (pct / 100.0)


def _penalty_goals_per90(df):
    req = ["Goals per 90", "Non-penalty goals per 90"]
    if _missing_cols(df, req):
        return _nan_series(df)
    goals = _numeric(df, "Goals per 90")
    np_goals = _numeric(df, "Non-penalty goals per 90")
    return goals - np_goals


def _won_offensive_duels_per90(df):
    req = ["Offensive duels per 90", "Offensive duels won, %"]
    if _missing_cols(df, req):
        return _nan_series(df)
    duels = _numeric(df, "Offensive duels per 90")
    pct = _numeric(df, "Offensive duels won, %")
    return duels * (pct / 100.0)


def _successful_dribbles_per90(df):
    req = ["Dribbles per 90", "Successful dribbles, %"]
    if _missing_cols(df, req):
        return _nan_series(df)
    drib = _numeric(df, "Dribbles per 90")
    pct = _numeric(df, "Successful dribbles, %")
    return drib * (pct / 100.0)


def _acceleration_pct_rank_within_tier(df):
    req = ["Accelerations per 90", "tier"]
    if _missing_cols(df, req):
        return _nan_series(df)
    vals = _numeric(df, "Accelerations per 90")
    tmp = pd.DataFrame({"tier": df["tier"], "v": vals}, index=df.index)
    return tmp.groupby("tier", dropna=False)["v"].transform(
        lambda s: s.rank(pct=True, na_option="keep")
    ).astype("float64")


def _progressive_pass_pct_rank_within_tier(df):
    req = ["Progressive passes per 90", "tier"]
    if _missing_cols(df, req):
        return _nan_series(df)
    vals = _numeric(df, "Progressive passes per 90")
    tmp = pd.DataFrame({"tier": df["tier"], "v": vals}, index=df.index)
    return tmp.groupby("tier", dropna=False)["v"].transform(
        lambda s: s.rank(pct=True, na_option="keep")
    ).astype("float64")


def _penalty_taker_flag(df):
    req = ["Penalties taken"]
    out = pd.Series(np.nan, index=df.index, dtype="object")
    if _missing_cols(df, req):
        return out
    pen = _numeric(df, "Penalties taken")
    out[pen >= 1] = "taker"
    out[pen == 0] = "non_taker"
    return out


def _log10_mv_start(df):
    req = ["mv_start_eur"]
    if _missing_cols(df, req):
        return _nan_series(df)
    mv = _numeric(df, "mv_start_eur")
    out = _nan_series(df)
    pos = mv > 0
    out[pos] = np.log10(mv[pos])
    return out


def generate_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["creator_share_of_expected_involvement"] = _creator_share_of_expected_involvement(df)
    result["shots_on_target_per90"] = _shots_on_target_per90(df)
    result["penalty_goals_per90"] = _penalty_goals_per90(df)
    result["won_offensive_duels_per90"] = _won_offensive_duels_per90(df)
    result["successful_dribbles_per90"] = _successful_dribbles_per90(df)
    result["acceleration_pct_rank_within_tier"] = _acceleration_pct_rank_within_tier(df)
    result["progressive_pass_pct_rank_within_tier"] = _progressive_pass_pct_rank_within_tier(df)
    result["penalty_taker_flag"] = _penalty_taker_flag(df)
    result["log10_mv_start"] = _log10_mv_start(df)
    return result