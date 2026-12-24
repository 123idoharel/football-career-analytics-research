def _numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(num, den):
    den = den.where(den != 0)
    return num / den


def _shrink_save_rate(df):
    sr = _numeric(df, "Save rate, %")
    spa = _numeric(df, "Shots against per 90")
    minutes = _numeric(df, "minutes")
    if sr is None or spa is None or minutes is None or "tier" not in df.columns:
        return _nan_series(df)
    tier = df["tier"]
    n = spa * minutes / 90.0
    # m is already in percent units (same scale as save rate), so no x100 scaling.
    m = sr.groupby(tier).transform("mean")
    denom = n + 100.0
    valid = sr.notna() & n.notna() & m.notna() & tier.notna() & (denom > 0)
    out = (sr * n + m * 100.0 * 0 + m * 100.0 * 0) # placeholder replaced below
    out = (sr * n + m * 100.0) / denom
    out = out.where(valid)
    return out


def _elite_shot_stopper_flag(df):
    pg = _numeric(df, "Prevented goals per 90")
    if pg is None or "tier" not in df.columns:
        return _nan_series(df)
    tier = df["tier"]
    thr = pg.groupby(tier).transform(lambda s: s.quantile(0.9))
    valid = pg.notna() & thr.notna() & tier.notna()
    flag = (pg > thr).astype("float64")
    return flag.where(valid)


def _shots_faced_total(df):
    spa = _numeric(df, "Shots against per 90")
    minutes = _numeric(df, "minutes")
    if spa is None or minutes is None:
        return _nan_series(df)
    return spa * minutes / 90.0


def _shots_faced_vs_club_tier(df):
    spa = _numeric(df, "Shots against per 90")
    if spa is None or "club_tier" not in df.columns:
        return _nan_series(df)
    club_tier = df["club_tier"]
    mean = spa.groupby(club_tier).transform("mean")
    std = spa.groupby(club_tier).transform("std")
    std = std.where((std != 0) & std.notna())
    return (spa - mean) / std


def _xg_per_shot_faced(df):
    xg = _numeric(df, "xG against per 90")
    spa = _numeric(df, "Shots against per 90")
    if xg is None or spa is None:
        return _nan_series(df)
    return _safe_divide(xg, spa)


def _completed_long_passes_per_90(df):
    lp = _numeric(df, "Long passes per 90")
    acc = _numeric(df, "Accurate long passes, %")
    if lp is None or acc is None:
        return _nan_series(df)
    return lp * acc / 100.0


def _long_pass_share_of_distribution(df):
    lp = _numeric(df, "Long passes per 90")
    pp = _numeric(df, "Passes per 90")
    if lp is None or pp is None:
        return _nan_series(df)
    return _safe_divide(lp, pp)


def _market_value_log_growth(df):
    start = _numeric(df, "mv_start_eur")
    end = _numeric(df, "mv_end_eur")
    if start is None or end is None:
        return _nan_series(df)
    valid = (start > 0) & (end > 0)
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out[valid] = np.log(end[valid]) - np.log(start[valid])
    return out


def _minutes_per_appearance_share(df):
    minutes = _numeric(df, "minutes")
    matches = _numeric(df, "matches")
    if minutes is None or matches is None:
        return _nan_series(df)
    den = (matches * 90.0).where(matches > 0)
    return minutes / den


def _young_player_at_top_club_flag(df):
    age = _numeric(df, "age")
    tier = _numeric(df, "club_tier")
    if age is None or tier is None:
        return _nan_series(df)
    valid = age.notna() & tier.notna()
    flag = ((age <= 23) & (tier == 1)).astype("float64")
    return flag.where(valid)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["save_rate_shrunk_to_tier"] = _shrink_save_rate(df)
    out["elite_shot_stopper_flag"] = _elite_shot_stopper_flag(df)
    out["shots_faced_total"] = _shots_faced_total(df)
    out["shots_faced_vs_club_tier"] = _shots_faced_vs_club_tier(df)
    out["xg_per_shot_faced"] = _xg_per_shot_faced(df)
    out["completed_long_passes_per_90"] = _completed_long_passes_per_90(df)
    out["long_pass_share_of_distribution"] = _long_pass_share_of_distribution(df)
    out["market_value_log_growth"] = _market_value_log_growth(df)
    out["minutes_per_appearance_share"] = _minutes_per_appearance_share(df)
    out["young_player_at_top_club_flag"] = _young_player_at_top_club_flag(df)
    return out