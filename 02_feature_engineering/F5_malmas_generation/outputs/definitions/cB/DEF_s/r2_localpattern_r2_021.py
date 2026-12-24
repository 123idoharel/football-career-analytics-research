def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _log_mv_gap_within_tier(df):
    name = "log_mv_end_gap_within_club_tier"
    if not _columns_present(df, ["mv_end_eur", "club_tier"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)

    mv = _numeric_series(df, "mv_end_eur")
    lm = pd.Series(np.log(mv.where(mv > 0)).values, index=range(len(df)))
    tiers = df["club_tier"].values

    g = lm.groupby(tiers)
    group_mean = pd.Series(g.transform("mean").values, index=range(len(df)))
    group_count = pd.Series(g.transform("count").values, index=range(len(df)))

    out = (lm - group_mean).where(group_count > 1)
    return pd.Series(out.values, index=df.index, dtype=float, name=name)


def _attacking_to_defensive_ratio(df):
    name = "attacking_to_defensive_action_ratio"
    if not _columns_present(df, ["Successful attacking actions per 90", "Successful defensive actions per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    att = _numeric_series(df, "Successful attacking actions per 90")
    dfn = _numeric_series(df, "Successful defensive actions per 90")
    out = att / dfn.where(dfn > 0)
    return out.rename(name)


def _deep_cross_share(df):
    name = "deep_cross_share"
    if not _columns_present(df, ["Deep completed crosses per 90", "Crosses per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    deep = _numeric_series(df, "Deep completed crosses per 90")
    crosses = _numeric_series(df, "Crosses per 90")
    out = deep / crosses.where(crosses > 0)
    return out.rename(name)


def _completed_box_entries_per_90(df):
    name = "completed_box_entries_per_90"
    if not _columns_present(df, ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    passes = _numeric_series(df, "Passes to penalty area per 90")
    acc = _numeric_series(df, "Accurate passes to penalty area, %")
    out = passes * acc / 100.0
    return out.rename(name)


def _forward_pass_share(df):
    name = "forward_pass_share"
    if not _columns_present(df, ["Forward passes per 90", "Passes per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    fwd = _numeric_series(df, "Forward passes per 90")
    passes = _numeric_series(df, "Passes per 90")
    out = fwd / passes.where(passes > 0)
    return out.rename(name)


def _successful_defensive_duels_per_90(df):
    name = "successful_defensive_duels_per_90"
    if not _columns_present(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    duels = _numeric_series(df, "Defensive duels per 90")
    won = _numeric_series(df, "Defensive duels won, %")
    out = duels * won / 100.0
    return out.rename(name)


def _successful_dribbles_per_90(df):
    name = "successful_dribbles_per_90"
    if not _columns_present(df, ["Dribbles per 90", "Successful dribbles, %"]):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    drib = _numeric_series(df, "Dribbles per 90")
    succ = _numeric_series(df, "Successful dribbles, %")
    out = drib * succ / 100.0
    return out.rename(name)


def derive_features(df):
    features = [
        _log_mv_gap_within_tier(df),
        _attacking_to_defensive_ratio(df),
        _deep_cross_share(df),
        _completed_box_entries_per_90(df),
        _forward_pass_share(df),
        _successful_defensive_duels_per_90(df),
        _successful_dribbles_per_90(df),
    ]
    result = pd.concat(features, axis=1)
    result.index = df.index
    return result