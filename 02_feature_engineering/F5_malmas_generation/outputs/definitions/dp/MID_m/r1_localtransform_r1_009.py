def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, prefix, slots=(1, 2, 3, 4, 5)):
    return pd.DataFrame(
        {k: _numeric_col(df, f"{prefix}_s{k}") for k in slots},
        index=df.index,
    )


def _tier_series(df):
    if "tier_s1" in df.columns:
        return df["tier_s1"]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _tier_peer_deviation(values, tiers):
    tier_median = values.groupby(tiers).transform("median")
    return values - tier_median


def f(df):
    out = pd.DataFrame(index=df.index)

    # 1. Completed penalty-area passes per 90 (s1)
    acc_pct = _numeric_col(df, "Accurate passes to penalty area, %_s1")
    pen_per90 = _numeric_col(df, "Passes to penalty area per 90_s1")
    out["completed_penalty_area_passes_per90_s1"] = (acc_pct / 100.0) * pen_per90

    # 2. Progressive passes per 90 volatility (sample std, ddof=1)
    prog = _slot_frame(df, "Progressive passes per 90")
    prog_count = prog.notna().sum(axis=1)
    prog_std = prog.std(axis=1, ddof=1, skipna=True)
    out["progressive_passes_per90_volatility"] = prog_std.where(prog_count >= 2)

    # 3. Aerial duels won per 90, mean over observed slots where both fields present
    aerial_n = _slot_frame(df, "Aerial duels per 90")
    aerial_pct = _slot_frame(df, "Aerial duels won, %")
    aerial_won_p90 = (aerial_pct / 100.0) * aerial_n  # NaN where either is NaN
    out["aerial_duels_won_per90_mean_observed"] = aerial_won_p90.mean(axis=1, skipna=True)

    # 4. Defensive duel success deviation from tier median (s1)
    tiers = _tier_series(df)
    def_duel = _numeric_col(df, "Defensive duels won, %_s1")
    out["defensive_duel_success_peer_deviation_s1"] = _tier_peer_deviation(def_duel, tiers)

    # 5. Progressive passes per 90 deviation from tier median (s1)
    prog_s1 = _numeric_col(df, "Progressive passes per 90_s1")
    out["progressive_passes_per90_peer_deviation_s1"] = _tier_peer_deviation(prog_s1, tiers)

    # 6. Interceptions per 90: mean over observed slots, then population percentile rank
    intercept = _slot_frame(df, "Interceptions per 90")
    intercept_mean = intercept.mean(axis=1, skipna=True)
    out["interceptions_per90_population_percentile"] = intercept_mean.rank(
        pct=True, method="average", na_option="keep"
    )

    # 7. Long pass share (s1)
    long_p90 = _numeric_col(df, "Long passes per 90_s1")
    passes_p90 = _numeric_col(df, "Passes per 90_s1")
    valid_den = passes_p90.where(passes_p90 > 0)
    out["long_pass_share_s1"] = long_p90 / valid_den

    # 8. Long injury spell flag (max inj days >= 60 over observed slots)
    inj = _slot_frame(df, "inj_max_days")
    inj_max = inj.max(axis=1, skipna=True)
    flag = (inj_max >= 60).astype(float)
    out["long_injury_spell_flag_observed"] = flag.where(inj_max.notna())

    # 9. Minutes share of full matches over observed slots
    mins = _slot_frame(df, "minutes")
    mats = _slot_frame(df, "matches")
    both_obs = mins.notna() & mats.notna()
    mins_obs = mins.where(both_obs)
    mats_obs = mats.where(both_obs)
    total_mins = mins_obs.sum(axis=1, min_count=1)
    total_mats = mats_obs.sum(axis=1, min_count=1)
    denom = 90.0 * total_mats
    out["minutes_share_of_full_matches_observed"] = (total_mins / denom).where(denom != 0)

    # 10. Log market value (pre-transfer) percentile rank
    mv = _numeric_col(df, "mv_pre_transfer_eur")
    log_mv = pd.Series(np.log1p(mv.where(mv >= 0)), index=df.index, dtype=float)
    out["log_market_value_pre_transfer_percentile"] = log_mv.rank(
        pct=True, method="average", na_option="keep"
    )

    return out