def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _season_valuation_log_change(df):
    start = _numeric_column(df, "mv_season_start_eur")
    end = _numeric_column(df, "mv_season_end_eur")
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    ratio = (end[valid] / start[valid])
    result.loc[valid] = np.log(ratio)
    return result


def _tier_relative_valuation_percentile(df):
    end = _numeric_column(df, "mv_season_end_eur")
    tier = _numeric_column(df, "tier")
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    valid = end.notna() & tier.notna()
    if valid.any():
        result.loc[valid] = end[valid].groupby(tier[valid]).rank(pct=True)
    return result


def _elite_exposure_minutes(df):
    minutes = _numeric_column(df, "minutes")
    tier = _numeric_column(df, "tier")
    return minutes * (9 - tier)


def _successful_progressive_passes_per_90(df):
    ppn = _numeric_column(df, "Progressive passes per 90")
    acc = _numeric_column(df, "Accurate progressive passes, %")
    return ppn * acc / 100.0


def _shots_per_box_touch(df):
    shots = _numeric_column(df, "Shots per 90")
    touches = _numeric_column(df, "Touches in box per 90")
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    valid = shots.notna() & touches.notna() & (touches > 0)
    result.loc[valid] = shots[valid] / touches[valid]
    return result


def _defensive_duels_won_per_90(df):
    sad = _numeric_column(df, "Successful defensive actions per 90")
    dduel = _numeric_column(df, "Defensive duels won, %")
    return sad * dduel / 100.0


def _aerial_wins_per_90_per_cm(df):
    ad = _numeric_column(df, "Aerial duels per 90")
    adw = _numeric_column(df, "Aerial duels won, %")
    height = _numeric_column(df, "height")
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    valid = ad.notna() & adw.notna() & height.notna() & (height > 0)
    result.loc[valid] = (ad[valid] * adw[valid] / 100.0) / height[valid] * 100.0
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["season_valuation_log_change"] = _season_valuation_log_change(df)
    out["tier_relative_valuation_percentile"] = _tier_relative_valuation_percentile(df)
    out["elite_exposure_minutes"] = _elite_exposure_minutes(df)
    out["successful_progressive_passes_per_90"] = _successful_progressive_passes_per_90(df)
    out["shots_per_box_touch"] = _shots_per_box_touch(df)
    out["defensive_duels_won_per_90"] = _defensive_duels_won_per_90(df)
    out["aerial_wins_per_90_per_cm"] = _aerial_wins_per_90_per_cm(df)
    return out