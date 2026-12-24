def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _get_key(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="object")
    return df[col]


def _group_demeaned_log(values, keys):
    positive = values.where(values > 0)
    logv = np.log(positive)
    group_mean = logv.groupby(keys).transform("mean")
    result = logv - group_mean
    return result.where(keys.notna() & positive.notna())


def _group_zscore(values, keys):
    grouped = values.groupby(keys)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    z = (values - group_mean) / group_std
    valid = (
        keys.notna()
        & values.notna()
        & group_std.notna()
        & (group_std != 0)
    )
    return z.where(valid)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # valuation_vs_club_tier_peers
    mv_end = _get_numeric(df, "mv_season_end_eur")
    club_tier = _get_key(df, "club_tier")
    out["valuation_vs_club_tier_peers"] = _group_demeaned_log(mv_end, club_tier)

    # progressive_carry_share
    runs = _get_numeric(df, "Progressive runs per 90")
    passes = _get_numeric(df, "Progressive passes per 90")
    denom = runs + passes
    out["progressive_carry_share"] = (runs / denom).where(
        denom > 0
    )

    # aerial_volume_vs_tier_peers_z
    tier = _get_key(df, "tier")
    aerial = _get_numeric(df, "Aerial duels per 90")
    out["aerial_volume_vs_tier_peers_z"] = _group_zscore(aerial, tier)

    # start_valuation_vs_tier_peers
    mv_start = _get_numeric(df, "mv_season_start_eur")
    out["start_valuation_vs_tier_peers"] = _group_demeaned_log(mv_start, tier)

    # direct_build_up_share
    long_passes = _get_numeric(df, "Long passes per 90")
    all_passes = _get_numeric(df, "Passes per 90")
    out["direct_build_up_share"] = (long_passes / all_passes).where(
        all_passes > 0
    )

    # season_availability_share
    inj = _get_numeric(df, "inj_days_out").clip(lower=0)
    out["season_availability_share"] = (
        1.0 - inj.clip(upper=365.0) / 365.0
    ).clip(lower=0.0, upper=1.0)

    # offensive_duel_wins_per_90
    off_duels = _get_numeric(df, "Offensive duels per 90")
    off_win_pct = _get_numeric(df, "Offensive duels won, %")
    out["offensive_duel_wins_per_90"] = off_duels * off_win_pct / 100.0

    # shot_blocking_vs_club_tier_z
    blocks = _get_numeric(df, "Shots blocked per 90")
    out["shot_blocking_vs_club_tier_z"] = _group_zscore(blocks, club_tier)

    return out