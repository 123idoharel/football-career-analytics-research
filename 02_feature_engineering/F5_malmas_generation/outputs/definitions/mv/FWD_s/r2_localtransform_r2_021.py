def _get_numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _get_tier(df):
    if "tier" not in df.columns:
        return None
    return df["tier"]


def _tier_pct_rank(values, tier, min_valid=5):
    if values is None or tier is None:
        return pd.Series(np.nan, index=df_index_fallback(values, tier), dtype="float64")
    valid_counts = values.groupby(tier).transform("count")
    ranked = values.groupby(tier).rank(pct=True)
    mask = (valid_counts >= min_valid) & values.notna() & tier.notna()
    return ranked.where(mask)


def _tier_z(values, tier):
    if values is None or tier is None:
        return pd.Series(np.nan, index=df_index_fallback(values, tier), dtype="float64")
    grouped = values.groupby(tier)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    std = std.where(std != 0)
    z = (values - mean) / std
    return z.where(std.notna() & values.notna() & tier.notna())


def df_index_fallback(values, tier):
    if values is not None:
        return values.index
    if tier is not None:
        return tier.index
    return None


def derive_features(df):
    index = df.index
    tier = _get_tier(df)
    if tier is None:
        tier = pd.Series(np.nan, index=index, dtype="object")

    key_passes = _get_numeric_column(df, "Key passes per 90")
    prog_passes = _get_numeric_column(df, "Progressive passes per 90")
    deep_comp = _get_numeric_column(df, "Deep completions per 90")
    off_duels_pct = _get_numeric_column(df, "Offensive duels won, %")
    age = _get_numeric_column(df, "age")
    def_duels = _get_numeric_column(df, "Defensive duels per 90")
    npg = _get_numeric_column(df, "Non-penalty goals per 90")
    goals = _get_numeric_column(df, "Goals per 90")

    out = pd.DataFrame(index=index)

    if key_passes is not None:
        out["chance_creation_pct_rank_within_tier"] = _tier_pct_rank(key_passes, tier)
    else:
        out["chance_creation_pct_rank_within_tier"] = np.nan

    if prog_passes is not None:
        out["progression_z_within_tier"] = _tier_z(prog_passes, tier)
    else:
        out["progression_z_within_tier"] = np.nan

    if deep_comp is not None:
        out["deep_involvement_pct_rank_within_tier"] = _tier_pct_rank(deep_comp, tier)
    else:
        out["deep_involvement_pct_rank_within_tier"] = np.nan

    if off_duels_pct is not None:
        out["attacking_duel_success_pct_rank_within_tier"] = _tier_pct_rank(off_duels_pct, tier)
    else:
        out["attacking_duel_success_pct_rank_within_tier"] = np.nan

    if age is not None:
        out["age_z_within_tier"] = _tier_z(age, tier)
    else:
        out["age_z_within_tier"] = np.nan

    if def_duels is not None:
        out["pressing_workload_z_within_tier"] = _tier_z(def_duels, tier)
    else:
        out["pressing_workload_z_within_tier"] = np.nan

    if npg is not None:
        out["elite_open_play_scorer_flag"] = (npg >= 0.55).astype("float64").where(npg.notna())
    else:
        out["elite_open_play_scorer_flag"] = np.nan

    if goals is not None and npg is not None:
        denom = goals.where(goals != 0)
        share = (goals - npg) / denom
        out["penalty_goal_dependence_share"] = share.where(
            goals.notna() & npg.notna() & (goals != 0)
        )
    else:
        out["penalty_goal_dependence_share"] = np.nan

    return out