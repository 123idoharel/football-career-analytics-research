def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _first_available(df, names):
    for n in names:
        if n in df.columns:
            return pd.to_numeric(df[n], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numer, denom):
    denom_guarded = denom.where(denom > 0)
    return numer / denom_guarded


def engineer_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    save_rate = _numeric_col(df, "Save rate, %")
    xg_against = _numeric_col(df, "xG against per 90")
    shots_against = _numeric_col(df, "Shots against per 90")
    exits = _numeric_col(df, "Exits per 90")
    long_passes = _numeric_col(df, "Long passes per 90")
    passes = _numeric_col(df, "Passes per 90")
    acc_long = _numeric_col(df, "Accurate long passes, %")
    avg_long_len = _numeric_col(df, "Average long pass length, m")
    clean_sheet = _first_available(df, ["clean_sheet_rate", "Clean sheet rate"])
    conceded = _numeric_col(df, "Conceded goals per 90")
    mv_start = _numeric_col(df, "mv_start_eur")
    mv_end = _numeric_col(df, "mv_end_eur")
    inj_days = _numeric_col(df, "inj_days_out")
    matches = _numeric_col(df, "matches")
    club_tier = df["club_tier"] if "club_tier" in df.columns else pd.Series(np.nan, index=df.index)

    # save_rate_minus_expected_gk
    expected_save_pct = 100 * (1 - _safe_divide(xg_against, shots_against))
    out["save_rate_minus_expected_gk"] = save_rate - expected_save_pct

    # shot_quality_faced
    out["shot_quality_faced"] = _safe_divide(xg_against, shots_against)

    # sweeping_aggression_ratio
    out["sweeping_aggression_ratio"] = _safe_divide(exits, shots_against)

    # distribution_directness
    out["distribution_directness"] = _safe_divide(long_passes, passes)

    # successful_long_pass_range
    out["successful_long_pass_range"] = long_passes * (acc_long / 100) * (avg_long_len / 100)

    # shutout_conversion
    out["shutout_conversion"] = _safe_divide(clean_sheet, conceded)

    # valuation_percentile_within_club_tier
    pct = pd.Series(np.nan, index=df.index, dtype="float64")
    mask = club_tier.notna() & mv_start.notna()
    if mask.any():
        ranked = mv_start[mask].groupby(club_tier[mask]).rank(pct=True)
        pct.loc[mask] = ranked
    out["valuation_percentile_within_club_tier"] = pct

    # in_season_valuation_momentum
    out["in_season_valuation_momentum"] = _safe_divide(mv_end - mv_start, mv_start)

    # injury_days_per_appearance
    out["injury_days_per_appearance"] = _safe_divide(inj_days, matches)

    return out