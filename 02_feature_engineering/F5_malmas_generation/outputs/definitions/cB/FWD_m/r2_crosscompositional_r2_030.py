def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _ratio(num, den, require_positive_den=True):
    num = num.astype(float)
    den = den.astype(float)
    valid = num.notna() & den.notna()
    if require_positive_den:
        valid = valid & (den > 0)
    else:
        valid = valid & (den != 0)
    den_safe = den.where(valid, 1.0).to_numpy()
    out = np.where(valid.to_numpy(), num.to_numpy() / den_safe, np.nan)
    return pd.Series(out, index=num.index, dtype=float)


def _tier_step_up(tier_1, tier_2, tier_3, tier_4, tier_5):
    old_tier = pd.Series(np.nan, index=tier_1.index, dtype=float)
    for t in (tier_2, tier_3, tier_4, tier_5):
        mask = t.notna()
        old_tier = old_tier.where(~mask, t)
    valid = old_tier.notna() & tier_1.notna()
    out = np.where(valid.to_numpy(), old_tier.to_numpy() - tier_1.to_numpy(), np.nan)
    return pd.Series(out, index=tier_1.index, dtype=float)


def _derive_features(df):
    out = pd.DataFrame(index=df.index)

    # valuation_to_career_peak_fee_s1
    mv_end = _col(df, "mv_end_eur_s1")
    tm_peak = _col(df, "tm_prior_max_fee_eur_s1")
    out["valuation_to_career_peak_fee_s1"] = _ratio(mv_end, tm_peak, require_positive_den=True)

    # box_conversion_rate_s1
    goals90 = _col(df, "Goals per 90_s1")
    box_touch90 = _col(df, "Touches in box per 90_s1")
    out["box_conversion_rate_s1"] = _ratio(goals90, box_touch90, require_positive_den=True)

    # tier_step_up_since_oldest_observed
    tier_1 = _col(df, "tier_s1")
    tier_2 = _col(df, "tier_s2")
    tier_3 = _col(df, "tier_s3")
    tier_4 = _col(df, "tier_s4")
    tier_5 = _col(df, "tier_s5")
    out["tier_step_up_since_oldest_observed"] = _tier_step_up(tier_1, tier_2, tier_3, tier_4, tier_5)

    # successful_dribbles_per90_s1
    dribbles90 = _col(df, "Dribbles per 90_s1")
    succ_pct = _col(df, "Successful dribbles, %_s1")
    out["successful_dribbles_per90_s1"] = dribbles90 * (succ_pct / 100.0)

    # availability_adjusted_minutes_s1
    minutes = _col(df, "minutes_s1")
    inj_days = _col(df, "inj_days_out_s1")
    capped_days = np.minimum(inj_days, 365.0)
    out["availability_adjusted_minutes_s1"] = minutes * (1.0 - capped_days / 365.0)

    # final_third_involvement_share_s1
    ft_passes90 = _col(df, "Passes to final third per 90_s1")
    passes90 = _col(df, "Passes per 90_s1")
    out["final_third_involvement_share_s1"] = _ratio(ft_passes90, passes90, require_positive_den=True)

    # on_target_conversion_s1
    shots90 = _col(df, "Shots per 90_s1")
    on_target_pct = _col(df, "Shots on target, %_s1")
    on_target_shots90 = shots90 * (on_target_pct / 100.0)
    out["on_target_conversion_s1"] = _ratio(goals90, on_target_shots90, require_positive_den=True)

    # valuation_per_minute_log_s1
    valid_log = mv_end.notna() & minutes.notna() & (mv_end > 0) & (minutes > 0)
    ratio_vals = np.where(
        valid_log.to_numpy(),
        mv_end.to_numpy() / np.where(valid_log.to_numpy(), minutes.to_numpy(), 1.0),
        np.nan,
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        log_vals = np.where(valid_log.to_numpy(), np.log(np.where(valid_log.to_numpy(), ratio_vals, 1.0)), np.nan)
    out["valuation_per_minute_log_s1"] = pd.Series(log_vals, index=df.index, dtype=float)

    # chance_creation_to_shooting_ratio_s1
    key_passes90 = _col(df, "Key passes per 90_s1")
    out["chance_creation_to_shooting_ratio_s1"] = _ratio(key_passes90, shots90, require_positive_den=True)

    # avg_injury_duration_s1
    inj_count = _col(df, "inj_count_s1")
    out["avg_injury_duration_s1"] = _ratio(inj_days, inj_count, require_positive_den=True)

    return out


def derive_features(df):
    required = [
        "mv_end_eur_s1", "tm_prior_max_fee_eur_s1",
        "Goals per 90_s1", "Touches in box per 90_s1",
        "tier_s1", "tier_s2", "tier_s3", "tier_s4", "tier_s5",
        "Dribbles per 90_s1", "Successful dribbles, %_s1",
        "minutes_s1", "inj_days_out_s1",
        "Passes to final third per 90_s1", "Passes per 90_s1",
        "Shots per 90_s1", "Shots on target, %_s1",
        "Key passes per 90_s1", "inj_count_s1",
    ]
    _ = [c for c in required if c not in df.columns]
    return _derive_features(df)