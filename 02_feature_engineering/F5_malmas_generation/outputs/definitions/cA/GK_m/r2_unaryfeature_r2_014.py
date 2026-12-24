def _slot_columns(df, base):
    prefix = base + "_s"
    found = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                found.append((int(suffix), c))
    found.sort(key=lambda t: t[0])
    return [c for _, c in found]


def _numeric_slot_frame(df, base):
    cols = _slot_columns(df, base)
    if not cols:
        return None
    return pd.DataFrame(
        {c: pd.to_numeric(df[c], errors="coerce") for c in cols},
        index=df.index,
    )


def _numeric_col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def derive_features(df):
    out = {}

    # 1. Prevented goals per 90 - peak season observed
    slots = _numeric_slot_frame(df, "Prevented goals per 90")
    if slots is None:
        out["prevented_goals_peak_season_observed"] = _nan_series(df)
    else:
        out["prevented_goals_peak_season_observed"] = slots.max(axis=1, skipna=True).astype("float64")

    # 2. Save rate, %
    slots_sr = _numeric_slot_frame(df, "Save rate, %")
    if slots_sr is None:
        out["save_rate_peak_season_observed"] = _nan_series(df)
        out["save_rate_recent_deviation_from_career"] = _nan_series(df)
    else:
        out["save_rate_peak_season_observed"] = slots_sr.max(axis=1, skipna=True).astype("float64")

        s1 = _numeric_col(df, "Save rate, %_s1")
        if s1 is None:
            out["save_rate_recent_deviation_from_career"] = _nan_series(df)
        else:
            count = slots_sr.notna().sum(axis=1)
            career_mean = slots_sr.mean(axis=1, skipna=True)
            valid = s1.notna() & (count >= 2)
            dev = _nan_series(df)
            dev[valid] = s1[valid] - career_mean[valid]
            out["save_rate_recent_deviation_from_career"] = dev

    s1_sr = _numeric_col(df, "Save rate, %_s1")
    tier_s1 = _numeric_col(df, "tier_s1")
    if s1_sr is None or tier_s1 is None:
        out["save_rate_tier_weighted_s1"] = _nan_series(df)
    else:
        valid = s1_sr.notna() & tier_s1.notna()
        tw = _nan_series(df)
        tw[valid] = s1_sr[valid] * (9.0 - tier_s1[valid]) / 8.0
        out["save_rate_tier_weighted_s1"] = tw

    # 3. Shots against per 90 - recent vs career ratio
    slots_sa = _numeric_slot_frame(df, "Shots against per 90")
    s1_sa = _numeric_col(df, "Shots against per 90_s1")
    if slots_sa is None or s1_sa is None:
        out["shots_against_recent_vs_career_ratio"] = _nan_series(df)
    else:
        count = slots_sa.notna().sum(axis=1)
        career_mean = slots_sa.mean(axis=1, skipna=True)
        denom = career_mean.where(career_mean > 0)
        valid = s1_sa.notna() & (count >= 2) & denom.notna()
        ratio = _nan_series(df)
        ratio[valid] = s1_sa[valid] / denom[valid]
        out["shots_against_recent_vs_career_ratio"] = ratio

    # 4. Market value log gap to career peak fee
    mv = _numeric_col(df, "mv_end_eur_s1")
    fee = _numeric_col(df, "tm_prior_max_fee_eur_s1")
    if mv is None or fee is None:
        out["market_value_log_gap_to_career_peak_fee"] = _nan_series(df)
    else:
        valid = (mv > 0) & (fee > 0)
        gap = np.log(mv.where(valid)) - np.log(fee.where(valid))
        out["market_value_log_gap_to_career_peak_fee"] = gap.astype("float64")

    # 5. Forward passes per 90 - observed mean
    slots_fp = _numeric_slot_frame(df, "Forward passes per 90")
    if slots_fp is None:
        out["forward_passes_per90_observed_mean"] = _nan_series(df)
    else:
        out["forward_passes_per90_observed_mean"] = slots_fp.mean(axis=1, skipna=True).astype("float64")

    # 6. inj_count - observed mean per season
    slots_inj = _numeric_slot_frame(df, "inj_count")
    if slots_inj is None:
        out["injury_spells_per_season_observed_mean"] = _nan_series(df)
    else:
        out["injury_spells_per_season_observed_mean"] = slots_inj.mean(axis=1, skipna=True).astype("float64")

    return pd.DataFrame(out, index=df.index)