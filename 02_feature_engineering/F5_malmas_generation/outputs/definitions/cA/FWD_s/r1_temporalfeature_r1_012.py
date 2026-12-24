def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _missing_base_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _offensive_duels_won_per90(df):
    if _missing_base_columns(df, ["Offensive duels per 90", "Offensive duels won, %"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    duels = _numeric_column(df, "Offensive duels per 90")
    won_pct = _numeric_column(df, "Offensive duels won, %")
    return duels * won_pct / 100


def _box_touch_conversion(df):
    if _missing_base_columns(df, ["Goals per 90", "Touches in box per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    goals = _numeric_column(df, "Goals per 90")
    touches = _numeric_column(df, "Touches in box per 90")
    return _safe_ratio(goals, touches)


def _defensive_duels_won_per90(df):
    if _missing_base_columns(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    duels = _numeric_column(df, "Defensive duels per 90")
    won_pct = _numeric_column(df, "Defensive duels won, %")
    return duels * won_pct / 100


def _aerial_share_of_duels(df):
    if _missing_base_columns(df, ["Aerial duels per 90", "Duels per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    aerial = _numeric_column(df, "Aerial duels per 90")
    total = _numeric_column(df, "Duels per 90")
    return _safe_ratio(aerial, total)


def _six_yard_cross_share(df):
    if _missing_base_columns(df, ["Crosses to goalie box per 90", "Crosses per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    box = _numeric_column(df, "Crosses to goalie box per 90")
    crosses = _numeric_column(df, "Crosses per 90")
    return _safe_ratio(box, crosses)


def _long_pass_share(df):
    if _missing_base_columns(df, ["Long passes per 90", "Passes per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    long_passes = _numeric_column(df, "Long passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    return _safe_ratio(long_passes, passes)


def _fouls_drawn_share(df):
    if _missing_base_columns(df, ["Fouls suffered per 90", "Fouls per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    suffered = _numeric_column(df, "Fouls suffered per 90")
    committed = _numeric_column(df, "Fouls per 90")
    total = suffered + committed
    return _safe_ratio(suffered, total)


def _valuation_vs_output_gap_within_tier(df):
    if _missing_base_columns(df, ["mv_start_eur", "tier", "Non-penalty goals per 90"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    valuation = _numeric_column(df, "mv_start_eur")
    goals = _numeric_column(df, "Non-penalty goals per 90")
    tier = df["tier"]
    valid = tier.notna()

    val_pct = pd.Series(np.nan, index=df.index, dtype=float)
    goal_pct = pd.Series(np.nan, index=df.index, dtype=float)
    if valid.any():
        val_pct.loc[valid] = (
            valuation[valid].groupby(tier[valid]).rank(pct=True)
        )
        goal_pct.loc[valid] = (
            goals[valid].groupby(tier[valid]).rank(pct=True)
        )
    return val_pct - goal_pct


def _long_ball_distance_volume(df):
    if _missing_base_columns(df, ["Long passes per 90", "Average long pass length, m"]):
        return pd.Series(np.nan, index=df.index, dtype=float)
    long_passes = _numeric_column(df, "Long passes per 90")
    length = _numeric_column(df, "Average long pass length, m")
    return long_passes * length


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["offensive_duels_won_per90"] = _offensive_duels_won_per90(df)
    out["box_touch_conversion"] = _box_touch_conversion(df)
    out["defensive_duels_won_per90"] = _defensive_duels_won_per90(df)
    out["aerial_share_of_duels"] = _aerial_share_of_duels(df)
    out["six_yard_cross_share"] = _six_yard_cross_share(df)
    out["long_pass_share"] = _long_pass_share(df)
    out["fouls_drawn_share"] = _fouls_drawn_share(df)
    out["valuation_vs_output_gap_within_tier"] = _valuation_vs_output_gap_within_tier(df)
    out["long_ball_distance_volume"] = _long_ball_distance_volume(df)
    return out