def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base, slots):
    return pd.DataFrame(
        {k: _num(df, f"{base}_s{k}") for k in slots},
        index=df.index,
        dtype=float,
    )


def derive_features(df):
    idx = df.index
    S5 = [1, 2, 3, 4, 5]
    S3 = [1, 2, 3]
    out = {}

    # 1. valuation_to_career_peak_ratio_s1
    mv = _num(df, "mv_season_end_eur_s1")
    peak = _num(df, "tm_prior_max_fee_eur_s1")
    out["valuation_to_career_peak_ratio_s1"] = mv / peak.where(peak > 0)

    # 2. shot_stopping_overperformance_rate_s1
    prevented = _num(df, "Prevented goals per 90_s1")
    xg_s1 = _num(df, "xG against per 90_s1")
    out["shot_stopping_overperformance_rate_s1"] = prevented / xg_s1.where(xg_s1 > 0)

    # 3. shot_quality_faced_observed
    xg = _slot_frame(df, "xG against per 90", S5)
    sh = _slot_frame(df, "Shots against per 90", S5)
    valid = xg.notna() & sh.notna() & (sh > 0)
    num = (xg * sh).where(valid).sum(axis=1, min_count=1)
    den = sh.where(valid).sum(axis=1, min_count=1)
    out["shot_quality_faced_observed"] = num / den.where(den > 0)

    # 4. exits_per_shot_faced_s1
    exits = _num(df, "Exits per 90_s1")
    shots_s1 = _num(df, "Shots against per 90_s1")
    out["exits_per_shot_faced_s1"] = exits / shots_s1.where(shots_s1 > 0)

    # 5. career_minutes_per_age_year
    mins3 = _slot_frame(df, "minutes", S3)
    total_minutes = mins3.sum(axis=1, min_count=1)
    age = _num(df, "age_s1")
    age_scale = (age - 17).clip(lower=1)
    out["career_minutes_per_age_year"] = total_minutes / age_scale

    # 6. elite_club_starter_index_s1
    tier = _num(df, "club_tier_s1")
    mins_s1 = _num(df, "minutes_s1")
    matches_s1 = _num(df, "matches_s1")
    valid_elite = tier.notna() & mins_s1.notna() & matches_s1.notna() & (matches_s1 > 0)
    share = mins_s1 / (matches_s1.where(matches_s1 > 0) * 90)
    out["elite_club_starter_index_s1"] = ((5 - tier) * share).where(valid_elite)

    # 7. clean_sheet_rate_match_weighted_observed
    cs = _slot_frame(df, "clean_sheet_rate", S3)
    mt = _slot_frame(df, "matches", S3)
    valid_cs = cs.notna() & mt.notna() & (mt > 0)
    cs_num = (cs * mt).where(valid_cs).sum(axis=1, min_count=1)
    cs_den = mt.where(valid_cs).sum(axis=1, min_count=1)
    out["clean_sheet_rate_match_weighted_observed"] = cs_num / cs_den.where(cs_den > 0)

    # 8. save_rate_coefficient_of_variation_observed
    sr = _slot_frame(df, "Save rate, %", S5)
    sr_count = sr.notna().sum(axis=1)
    sr_mean = sr.mean(axis=1)
    sr_std = sr.std(axis=1, ddof=0)
    cv_ok = (sr_count >= 2) & (sr_mean != 0)
    out["save_rate_coefficient_of_variation_observed"] = (sr_std / sr_mean).where(cv_ok)

    # 9. long_pass_distance_volume_s1
    long_p = _num(df, "Long passes per 90_s1")
    avg_len = _num(df, "Average long pass length, m_s1")
    passes = _num(df, "Passes per 90_s1")
    out["long_pass_distance_volume_s1"] = (long_p * avg_len) / passes.where(passes > 0)

    return pd.DataFrame(out, index=idx)