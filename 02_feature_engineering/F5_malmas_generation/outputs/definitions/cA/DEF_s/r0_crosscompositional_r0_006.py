def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(num, den):
    num = pd.to_numeric(num, errors="coerce")
    den = pd.to_numeric(den, errors="coerce")
    result = np.where(den > 0, num / den, np.nan)
    result = pd.Series(result, index=num.index, dtype=float)
    return result.replace([np.inf, -np.inf], np.nan)


def _feature_padj_interceptions_tier_zscore(df):
    cols = ["PAdj Interceptions", "tier", "club_tier"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    x = _numeric(df, "PAdj Interceptions")
    frame = pd.DataFrame(
        {"x": x, "tier": df["tier"], "club_tier": df["club_tier"]},
        index=df.index,
    )
    grp = frame.groupby(["tier", "club_tier"])["x"]
    group_mean = grp.transform("mean")
    group_std = grp.transform(lambda s: s.std(ddof=0))
    group_std = group_std.where(group_std > 0, np.nan)
    z = (x - group_mean) / group_std
    return z.replace([np.inf, -np.inf], np.nan)


def _feature_progressive_pass_share_accuracy(df):
    cols = [
        "Progressive passes per 90",
        "Passes per 90",
        "Accurate progressive passes, %",
    ]
    if not _has_columns(df, cols):
        return _nan_series(df)
    prog = _numeric(df, "Progressive passes per 90")
    passes = _numeric(df, "Passes per 90")
    acc = _numeric(df, "Accurate progressive passes, %")
    share = _safe_divide(prog, passes)
    return share * (acc / 100.0)


def _feature_market_value_momentum(df):
    cols = ["mv_end_eur", "mv_start_eur"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    end = _numeric(df, "mv_end_eur")
    start = _numeric(df, "mv_start_eur")
    return _safe_divide(end, start)


def _feature_interception_share_of_defensive_actions(df):
    cols = ["Interceptions per 90", "Successful defensive actions per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    inter = _numeric(df, "Interceptions per 90")
    actions = _numeric(df, "Successful defensive actions per 90")
    return _safe_divide(inter, actions)


def _feature_aerial_wins_per_90(df):
    cols = ["Aerial duels per 90", "Aerial duels won, %"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    duels = _numeric(df, "Aerial duels per 90")
    won_pct = _numeric(df, "Aerial duels won, %")
    return duels * (won_pct / 100.0)


def _feature_injury_days_per_1000_minutes(df):
    cols = ["inj_days_out", "minutes"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    inj = _numeric(df, "inj_days_out")
    minutes = _numeric(df, "minutes")
    return _safe_divide(inj, minutes) * 1000.0


def _feature_minutes_per_appearance(df):
    cols = ["minutes", "matches"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    minutes = _numeric(df, "minutes")
    matches = _numeric(df, "matches")
    return _safe_divide(minutes, matches)


def _feature_foul_rate_per_defensive_duel(df):
    cols = ["Fouls per 90", "Defensive duels per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    fouls = _numeric(df, "Fouls per 90")
    duels = _numeric(df, "Defensive duels per 90")
    return _safe_divide(fouls, duels)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["padj_interceptions_tier_zscore"] = _feature_padj_interceptions_tier_zscore(df)
    out["progressive_pass_share_accuracy"] = _feature_progressive_pass_share_accuracy(df)
    out["market_value_momentum"] = _feature_market_value_momentum(df)
    out["interception_share_of_defensive_actions"] = _feature_interception_share_of_defensive_actions(df)
    out["aerial_wins_per_90"] = _feature_aerial_wins_per_90(df)
    out["injury_days_per_1000_minutes"] = _feature_injury_days_per_1000_minutes(df)
    out["minutes_per_appearance"] = _feature_minutes_per_appearance(df)
    out["foul_rate_per_defensive_duel"] = _feature_foul_rate_per_defensive_duel(df)
    return out