def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _masked_flag(cond, valid, index):
    out = pd.Series(np.nan, index=index, dtype="float64")
    if valid.any():
        out.loc[valid] = cond.loc[valid].astype("float64")
    return out


def _masked_value(values, valid, index):
    out = pd.Series(np.nan, index=index, dtype="float64")
    if valid.any():
        out.loc[valid] = values.loc[valid]
    return out


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    # 1. Smart passes z-score within tier
    spp = _numeric_column(df, "Smart passes per 90")
    if "tier" in df.columns:
        tier_key = df["tier"]
    else:
        tier_key = pd.Series(np.nan, index=index)
    try:
        grp = spp.groupby(tier_key)
        tier_mean = grp.transform("mean")
        tier_std = grp.transform("std")
    except Exception:
        tier_mean = pd.Series(np.nan, index=index, dtype="float64")
        tier_std = pd.Series(np.nan, index=index, dtype="float64")
    valid = spp.notna() & tier_mean.notna() & tier_std.notna() & (tier_std > 0)
    z_vals = (spp - tier_mean) / tier_std.where(tier_std > 0)
    out["smart_passes_z_within_tier"] = _masked_value(z_vals, valid, index)

    # 2. Progressive passes elite tail flag
    ppass = _numeric_column(df, "Progressive passes per 90")
    q95 = ppass.quantile(0.95) if ppass.notna().any() else np.nan
    if pd.notna(q95):
        valid = ppass.notna()
        out["progressive_pass_elite_tail_flag"] = _masked_flag(ppass >= q95, valid, index)
    else:
        out["progressive_pass_elite_tail_flag"] = pd.Series(np.nan, index=index, dtype="float64")

    # 3. Aerial volume-efficiency mismatch flag
    aer_vol = _numeric_column(df, "Aerial duels per 90")
    aer_win = _numeric_column(df, "Aerial duels won, %")
    q75_vol = aer_vol.quantile(0.75) if aer_vol.notna().any() else np.nan
    q25_win = aer_win.quantile(0.25) if aer_win.notna().any() else np.nan
    if pd.notna(q75_vol) and pd.notna(q25_win):
        valid = aer_vol.notna() & aer_win.notna()
        cond = (aer_vol >= q75_vol) & (aer_win < q25_win)
        out["aerial_volume_efficiency_mismatch_flag"] = _masked_flag(cond, valid, index)
    else:
        out["aerial_volume_efficiency_mismatch_flag"] = pd.Series(np.nan, index=index, dtype="float64")

    # 4. Sliding tackle engagement flag
    slide = _numeric_column(df, "Sliding tackles per 90")
    out["sliding_tackle_engagement_flag"] = _masked_flag(slide > 0, slide.notna(), index)

    # 5. Flank crossing asymmetry
    left = _numeric_column(df, "Crosses from left flank per 90")
    right = _numeric_column(df, "Crosses from right flank per 90")
    denom = left + right
    valid = left.notna() & right.notna() & (denom > 0)
    asym = (left - right) / denom.where(denom > 0)
    out["flank_crossing_asymmetry"] = _masked_value(asym, valid, index)

    # 6. League tier transition direction
    tier_num = _numeric_column(df, "tier")
    tier_d_num = _numeric_column(df, "tier_d")
    valid = tier_num.notna() & tier_d_num.notna()
    out["league_tier_transition_direction"] = _masked_value(tier_d_num - tier_num, valid, index)

    # 7. Low sample minutes flag
    minutes = _numeric_column(df, "minutes")
    q05 = minutes.quantile(0.05) if minutes.notna().any() else np.nan
    if pd.notna(q05):
        valid = minutes.notna()
        out["low_sample_minutes_flag"] = _masked_flag(minutes <= q05, valid, index)
    else:
        out["low_sample_minutes_flag"] = pd.Series(np.nan, index=index, dtype="float64")

    # 8. Severe injury absence flag
    inj = _numeric_column(df, "inj_days_out")
    q95_inj = inj.quantile(0.95) if inj.notna().any() else np.nan
    if pd.notna(q95_inj) and q95_inj > 0:
        valid = inj.notna()
        out["severe_injury_absence_flag"] = _masked_flag(inj >= q95_inj, valid, index)
    else:
        out["severe_injury_absence_flag"] = pd.Series(np.nan, index=index, dtype="float64")

    # 9. Club tier transition step
    club_tier = _numeric_column(df, "club_tier")
    club_tier_d = _numeric_column(df, "club_tier_d")
    valid = club_tier.notna() & club_tier_d.notna()
    out["club_tier_transition_step"] = _masked_value(club_tier_d - club_tier, valid, index)

    return out