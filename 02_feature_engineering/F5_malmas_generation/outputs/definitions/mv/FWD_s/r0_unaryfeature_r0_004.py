def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _indicator(series, predicate):
    out = pd.Series(np.nan, index=series.index, dtype=float)
    valid = series.notna()
    if valid.any():
        out.loc[valid] = predicate(series.loc[valid]).astype(float)
    return out


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def build_derived_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # log_mv_season_end_eur
    mv_end = _numeric_column(df, "mv_season_end_eur")
    if mv_end is None:
        out["log_mv_season_end_eur"] = _nan_series(idx)
    else:
        positive = mv_end > 0
        log_vals = pd.Series(np.nan, index=idx, dtype=float)
        log_vals.loc[positive] = np.log(mv_end.loc[positive])
        out["log_mv_season_end_eur"] = log_vals

    # mv_season_start_missing (no imputation, indicator only)
    mv_start_raw = df["mv_season_start_eur"] if "mv_season_start_eur" in df.columns else None
    if mv_start_raw is None:
        out["mv_season_start_missing"] = _nan_series(idx)
    else:
        out["mv_season_start_missing"] = pd.Series(
            pd.to_numeric(mv_start_raw, errors="coerce").isna().astype(float).values,
            index=idx,
            dtype=float,
        )

    # injury_share_of_season
    inj_days = _numeric_column(df, "inj_days_out")
    if inj_days is None:
        out["injury_share_of_season"] = _nan_series(idx)
    else:
        out["injury_share_of_season"] = inj_days / 365.0

    # years_past_peak and is_youth_profile
    age = _numeric_column(df, "age")
    if age is None:
        out["years_past_peak"] = _nan_series(idx)
        out["is_youth_profile"] = _nan_series(idx)
    else:
        past_peak = pd.Series(np.nan, index=idx, dtype=float)
        valid_age = age.notna()
        past_peak.loc[valid_age] = np.maximum(age.loc[valid_age] - 26, 0)
        out["years_past_peak"] = past_peak
        out["is_youth_profile"] = _indicator(age, lambda s: s <= 21)

    # low_minutes_flag
    minutes = _numeric_column(df, "minutes")
    if minutes is None:
        out["low_minutes_flag"] = _nan_series(idx)
    else:
        out["low_minutes_flag"] = _indicator(minutes, lambda s: s < 900)

    # is_designated_penalty_taker
    pens = _numeric_column(df, "Penalties taken")
    if pens is None:
        out["is_designated_penalty_taker"] = _nan_series(idx)
    else:
        out["is_designated_penalty_taker"] = _indicator(pens, lambda s: s > 0)

    # is_top_tier_league
    tier = _numeric_column(df, "tier")
    if tier is None:
        out["is_top_tier_league"] = _nan_series(idx)
    else:
        out["is_top_tier_league"] = _indicator(tier, lambda s: s <= 2)

    # is_recurrent_injury_profile
    inj_count = _numeric_column(df, "inj_count")
    if inj_count is None:
        out["is_recurrent_injury_profile"] = _nan_series(idx)
    else:
        out["is_recurrent_injury_profile"] = _indicator(inj_count, lambda s: s >= 2)

    return out