def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _numeric_slots(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    return pd.concat([_numeric_column(df, c).rename(c) for c in cols], axis=1)


def _tier_slots(df, n_slots=5):
    cols = [f"tier_s{k}" for k in range(1, n_slots + 1)]
    return pd.concat([_numeric_column(df, c).rename(c) for c in cols], axis=1)


def _defensive_duels_won_per_90_s1(df):
    volume = _numeric_column(df, "Defensive duels per 90_s1")
    accuracy = _numeric_column(df, "Defensive duels won, %_s1")
    return volume * accuracy / 100.0


def _interceptions_per_90_dispersion(df):
    slots = _numeric_slots(df, "Interceptions per 90")
    observed = slots.notna().sum(axis=1)
    std = slots.std(axis=1, ddof=0, skipna=True)
    return std.where(observed >= 2)


def _peak_successful_defensive_actions_per_90(df):
    slots = _numeric_slots(df, "Successful defensive actions per 90")
    observed = slots.notna().sum(axis=1)
    peak = slots.max(axis=1, skipna=True)
    return peak.where(observed >= 1)


def _share_of_seasons_in_tier_1(df):
    tiers = _tier_slots(df)
    observed = tiers.notna().sum(axis=1)
    tier1 = (tiers == 1).sum(axis=1)
    denom = observed.where(observed > 0)
    return tier1 / denom


def _log_progressive_pass_volume_trajectory(df):
    s1 = _numeric_column(df, "Progressive passes per 90_s1")
    s2 = _numeric_column(df, "Progressive passes per 90_s2")
    valid = s1.notna() & s2.notna() & (s1 > 0) & (s2 > 0)
    s1_safe = s1.where(valid)
    s2_safe = s2.where(valid)
    return np.log(s1_safe) - np.log(s2_safe)


def _accurate_long_passes_per_90_s1(df):
    volume = _numeric_column(df, "Long passes per 90_s1")
    accuracy = _numeric_column(df, "Accurate long passes, %_s1")
    return volume * accuracy / 100.0


def _age_band_at_cutoff(df):
    age = _numeric_column(df, "age_s1")
    bands = pd.cut(
        age,
        bins=[-np.inf, 21, 24, 28, np.inf],
        labels=["<=21", "22-24", "25-28", ">=29"],
        right=True,
    )
    return bands.astype(object)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["defensive_duels_won_per_90_s1"] = _defensive_duels_won_per_90_s1(df)
    out["interceptions_per_90_dispersion"] = _interceptions_per_90_dispersion(df)
    out["peak_successful_defensive_actions_per_90"] = _peak_successful_defensive_actions_per_90(df)
    out["share_of_seasons_in_tier_1"] = _share_of_seasons_in_tier_1(df)
    out["log_progressive_pass_volume_trajectory"] = _log_progressive_pass_volume_trajectory(df)
    out["accurate_long_passes_per_90_s1"] = _accurate_long_passes_per_90_s1(df)
    out["age_band_at_cutoff"] = _age_band_at_cutoff(df)
    return out


def f(df):
    return derive_features(df)