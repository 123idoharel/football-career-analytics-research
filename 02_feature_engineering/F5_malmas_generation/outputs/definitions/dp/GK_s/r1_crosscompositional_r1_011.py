def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _step_change_x_full_time_share(df):
    required = ["tier_d", "tier", "minutes", "matches"]
    if not _has_cols(df, required):
        return _nan_series(df)
    tier_d = _num(df, "tier_d")
    tier = _num(df, "tier")
    minutes = _num(df, "minutes")
    matches = _num(df, "matches")
    denom = (matches * 90).where(matches > 0)
    full_time_share = minutes / denom
    return (tier_d - tier) * full_time_share


def _market_value_vs_tier_level(df):
    required = ["mv_season_start_eur", "tier"]
    if not _has_cols(df, required):
        return _nan_series(df)
    mv = _num(df, "mv_season_start_eur")
    mv = mv.where(mv > 0)
    log_mv = np.log(mv)
    tier = _num(df, "tier")
    tier_mean_log = log_mv.groupby(tier).transform("mean")
    return log_mv - tier_mean_log


def _save_rate_vs_club_tier(df):
    required = ["Save rate, %", "club_tier"]
    if not _has_cols(df, required):
        return _nan_series(df)
    save_rate = _num(df, "Save rate, %")
    club_tier = df["club_tier"]
    return save_rate - save_rate.groupby(club_tier).transform("mean")


def _aerial_duels_won_per_90(df):
    required = ["Aerial duels per 90", "Aerial duels won, %"]
    if not _has_cols(df, required):
        return _nan_series(df)
    volume = _num(df, "Aerial duels per 90")
    pct = _num(df, "Aerial duels won, %")
    return volume * pct / 100


def _successful_vertical_passes_per_90(df):
    required = ["Vertical passes per 90", "Accurate vertical passes, %"]
    if not _has_cols(df, required):
        return _nan_series(df)
    volume = _num(df, "Vertical passes per 90")
    pct = _num(df, "Accurate vertical passes, %")
    return volume * pct / 100


def _long_minus_short_completion_gap(df):
    required = ["Accurate long passes, %", "Accurate short / medium passes, %"]
    if not _has_cols(df, required):
        return _nan_series(df)
    long_pct = _num(df, "Accurate long passes, %")
    short_pct = _num(df, "Accurate short / medium passes, %")
    return long_pct - short_pct


def _days_out_per_injury_spell(df):
    required = ["inj_days_out", "inj_count"]
    if not _has_cols(df, required):
        return _nan_series(df)
    days_out = _num(df, "inj_days_out")
    count = _num(df, "inj_count")
    return days_out / count.where(count > 0)


def compute_derived_features(df):
    builders = {
        "step_change_x_full_time_share": _step_change_x_full_time_share,
        "market_value_vs_tier_level": _market_value_vs_tier_level,
        "save_rate_vs_club_tier": _save_rate_vs_club_tier,
        "aerial_duels_won_per_90": _aerial_duels_won_per_90,
        "successful_vertical_passes_per_90": _successful_vertical_passes_per_90,
        "long_minus_short_completion_gap": _long_minus_short_completion_gap,
        "days_out_per_injury_spell": _days_out_per_injury_spell,
    }
    out = pd.DataFrame(index=df.index)
    for name, builder in builders.items():
        out[name] = builder(df).reindex(df.index).astype(float)
    return out