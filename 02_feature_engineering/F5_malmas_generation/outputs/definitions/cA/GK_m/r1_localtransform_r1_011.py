def _slot_values(df, template, slots=range(1, 6)):
    out = {}
    for k in slots:
        col = template.format(k)
        if col in df.columns:
            out[k] = pd.to_numeric(df[col], errors="coerce")
        else:
            out[k] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(out, index=df.index)


def _nanmean_rows(frame):
    return frame.mean(axis=1, skipna=True)


def _tag_share(values, predicate):
    observed = values.notna()
    tagged = predicate(values) & observed
    num = tagged.sum(axis=1).astype("float64")
    den = observed.sum(axis=1).astype("float64")
    return (num / den).where(den > 0)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. long_pass_share_observed_mean
    long_p = _slot_values(df, "Long passes per 90_s{}")
    passes = _slot_values(df, "Passes per 90_s{}")
    valid = passes.gt(0) & long_p.notna() & passes.notna()
    share = (long_p / passes).where(valid)
    out["long_pass_share_observed_mean"] = _nanmean_rows(share)

    # 2. save_rate_winsorized_mean
    save = _slot_values(df, "Save rate, %_s{}")
    clipped = save.clip(lower=60.5, upper=78.42)
    out["save_rate_winsorized_mean"] = _nanmean_rows(clipped)

    # 3. elite_save_season_share
    out["elite_save_season_share"] = _tag_share(save, lambda x: x > 73.68)

    # 4. prevented_goals_downside_season_share
    prevented = _slot_values(df, "Prevented goals per 90_s{}")
    out["prevented_goals_downside_season_share"] = _tag_share(
        prevented, lambda x: x < -0.2807
    )

    # 5. heavy_workload_season_share
    shots_against = _slot_values(df, "Shots against per 90_s{}")
    out["heavy_workload_season_share"] = _tag_share(
        shots_against, lambda x: x > 5.571
    )

    # 6. exits_per90_log1p_mean_observed
    exits = _slot_values(df, "Exits per 90_s{}")
    exits_log = np.log1p(exits.where(exits > -1))
    out["exits_per90_log1p_mean_observed"] = _nanmean_rows(exits_log)

    # 7. inj_max_spell_log1p_mean_observed
    inj = _slot_values(df, "inj_max_days_s{}")
    inj_log = np.log1p(inj.where(inj > -1))
    out["inj_max_spell_log1p_mean_observed"] = _nanmean_rows(inj_log)

    # 8. long_vs_short_pass_accuracy_gap_observed_mean
    acc_long = _slot_values(df, "Accurate long passes, %_s{}")
    acc_short = _slot_values(df, "Accurate short / medium passes, %_s{}")
    gap = (acc_long - acc_short).where(acc_long.notna() & acc_short.notna())
    out["long_vs_short_pass_accuracy_gap_observed_mean"] = _nanmean_rows(gap)

    # 9. shot_stopping_tier_contrast_s1
    prev_s1 = pd.to_numeric(df["Prevented goals per 90_s1"], errors="coerce") \
        if "Prevented goals per 90_s1" in df.columns \
        else pd.Series(np.nan, index=df.index, dtype="float64")
    tier_s1 = pd.to_numeric(df["tier_s1"], errors="coerce") \
        if "tier_s1" in df.columns \
        else pd.Series(np.nan, index=df.index, dtype="float64")
    prev_rank = prev_s1.rank(pct=True)
    contrast = prev_rank * ((9 - tier_s1) / 8)
    contrast = contrast.where(prev_s1.notna() & tier_s1.notna())
    out["shot_stopping_tier_contrast_s1"] = contrast

    return out