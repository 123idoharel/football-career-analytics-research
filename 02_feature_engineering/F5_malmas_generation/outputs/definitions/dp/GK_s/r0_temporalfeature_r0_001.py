def _numeric_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(numer, denom):
    denom_clean = denom.where(denom > 0)
    return numer / denom_clean


def _safe_log_ratio(numer, denom):
    valid = (numer > 0) & (denom > 0)
    ratio = (numer / denom.where(valid)).where(valid)
    return np.log(ratio)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    tier_d = _numeric_col(df, "tier_d")
    tier = _numeric_col(df, "tier")
    out["tier_step_change"] = tier_d - tier

    club_tier_d = _numeric_col(df, "club_tier_d")
    club_tier = _numeric_col(df, "club_tier")
    out["club_tier_step_change"] = club_tier_d - club_tier

    prevented = _numeric_col(df, "Prevented goals per 90")
    xg_against = _numeric_col(df, "xG against per 90")
    out["prevented_goals_share_of_xg_against"] = _safe_ratio(prevented, xg_against)

    minutes = _numeric_col(df, "minutes")
    matches = _numeric_col(df, "matches")
    out["minutes_per_appearance"] = _safe_ratio(minutes, matches)

    inj_days = _numeric_col(df, "inj_days_out")
    out["injury_days_per_appearance"] = _safe_ratio(inj_days, matches)

    exits = _numeric_col(df, "Exits per 90")
    shots_against = _numeric_col(df, "Shots against per 90")
    out["sweeping_intensity_vs_workload"] = _safe_ratio(exits, shots_against)

    long_passes = _numeric_col(df, "Long passes per 90")
    passes = _numeric_col(df, "Passes per 90")
    out["long_pass_directness_share"] = _safe_ratio(long_passes, passes)

    mv_pre = _numeric_col(df, "mv_pre_transfer_eur")
    mv_start = _numeric_col(df, "mv_season_start_eur")
    out["log_valuation_momentum"] = _safe_log_ratio(mv_pre, mv_start)

    return out