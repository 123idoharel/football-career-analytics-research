def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _tier_pctrank(df, col):
    values = _to_numeric(df, col)
    tier = df["tier"]
    return values.groupby(tier).rank(pct=True, na_option="keep")


def _safe_log1p(series):
    series = pd.to_numeric(series, errors="coerce")
    valid = series > -1
    out = pd.Series(np.nan, index=series.index, dtype="float64")
    out[valid] = np.log1p(series[valid].astype("float64"))
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    # Tier-relative percentile ranks
    if _has_columns(df, ["Defensive duels won, %", "tier"]):
        result["def_duel_win_pct_tier_pctrank"] = _tier_pctrank(
            df, "Defensive duels won, %"
        )

    if _has_columns(df, ["Successful defensive actions per 90", "tier"]):
        result["succ_def_actions_tier_pctrank"] = _tier_pctrank(
            df, "Successful defensive actions per 90"
        )

    if _has_columns(df, ["Interceptions per 90", "tier"]):
        result["interceptions_tier_pctrank"] = _tier_pctrank(
            df, "Interceptions per 90"
        )

    if _has_columns(df, ["Progressive passes per 90", "tier"]):
        result["progressive_passes_tier_pctrank"] = _tier_pctrank(
            df, "Progressive passes per 90"
        )

    # Aerial win rate combined with log-compressed volume
    if _has_columns(df, ["Aerial duels won, %", "Aerial duels per 90"]):
        win_pct = _to_numeric(df, "Aerial duels won, %")
        volume_log = _safe_log1p(df["Aerial duels per 90"])
        result["aerial_win_pct_x_volume_log"] = win_pct * volume_log

    # Log-compressed season-end market value
    if _has_columns(df, ["mv_season_end_eur"]):
        result["log_mv_season_end"] = _safe_log1p(df["mv_season_end_eur"])

    # Missingness indicator for season-start market value (no imputation)
    if _has_columns(df, ["mv_season_start_eur"]):
        mv_start = _to_numeric(df, "mv_season_start_eur")
        result["mv_start_missing_flag"] = mv_start.isna().astype("int64")

    # Log1p of injury days
    if _has_columns(df, ["inj_days_out"]):
        result["log_inj_days_out"] = _safe_log1p(df["inj_days_out"])

    # Implausible height flag (non-positive or below 150 cm); null where height is null
    if _has_columns(df, ["height"]):
        height = _to_numeric(df, "height")
        flag = ((height <= 0) | (height < 150)).astype("float64")
        flag[height.isna()] = np.nan
        result["height_implausible_flag"] = flag

    return result