def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _safe_divide(numer, denom):
    denom = denom.where(denom > 0)
    return numer / denom


def _long_pass_accuracy_gap(df):
    req = ["Accurate passes, %", "Accurate long passes, %"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    routine = _safe_numeric(df, "Accurate passes, %")
    long_acc = _safe_numeric(df, "Accurate long passes, %")
    return long_acc - routine


def _market_value_growth_within_season(df):
    req = ["mv_end_eur", "mv_start_eur"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    mv_end = _safe_numeric(df, "mv_end_eur")
    mv_start = _safe_numeric(df, "mv_start_eur")
    return (mv_end - mv_start) / mv_start.where(mv_start > 0)


def _defensive_share_of_duel_workload(df):
    req = ["Defensive duels per 90", "Offensive duels per 90"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    dfd = _safe_numeric(df, "Defensive duels per 90")
    ofd = _safe_numeric(df, "Offensive duels per 90")
    total = dfd + ofd
    return dfd / total.where(total > 0)


def _aerial_minus_ground_duel_profile(df):
    req = ["Aerial duels won, %", "Defensive duels won, %"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    aerial = _safe_numeric(df, "Aerial duels won, %")
    ground = _safe_numeric(df, "Defensive duels won, %")
    return aerial - ground


def _interceptions_tier_z(df):
    req = ["Interceptions per 90", "tier"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    val = _safe_numeric(df, "Interceptions per 90")
    tier = df["tier"]
    grouped = val.groupby(tier)
    gmean = grouped.transform("mean")
    gstd = grouped.transform("std")
    gcount = grouped.transform("count")
    gstd = gstd.where(gcount > 1)
    gstd = gstd.where(gstd != 0)
    return (val - gmean) / gstd


def _completed_passes_into_box_per_90(df):
    req = ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    passes = _safe_numeric(df, "Passes to penalty area per 90")
    acc = _safe_numeric(df, "Accurate passes to penalty area, %")
    return passes * acc / 100


def _card_rate_per_foul(df):
    req = ["Yellow cards per 90", "Fouls per 90"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    cards = _safe_numeric(df, "Yellow cards per 90")
    fouls = _safe_numeric(df, "Fouls per 90")
    return _safe_divide(cards, fouls)


def _offensive_duels_won_per_90(df):
    req = ["Offensive duels per 90", "Offensive duels won, %"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    off = _safe_numeric(df, "Offensive duels per 90")
    won = _safe_numeric(df, "Offensive duels won, %")
    return off * won / 100


def _carry_to_pass_ratio(df):
    req = ["Progressive runs per 90", "Progressive passes per 90"]
    if any(c not in df.columns for c in req):
        return _nan_series(df.index)
    runs = _safe_numeric(df, "Progressive runs per 90")
    passes = _safe_numeric(df, "Progressive passes per 90")
    return _safe_divide(runs, passes)


def derive_defender_features(df):
    out = pd.DataFrame(index=df.index)
    out["long_pass_accuracy_gap"] = _long_pass_accuracy_gap(df)
    out["market_value_growth_within_season"] = _market_value_growth_within_season(df)
    out["defensive_share_of_duel_workload"] = _defensive_share_of_duel_workload(df)
    out["aerial_minus_ground_duel_profile"] = _aerial_minus_ground_duel_profile(df)
    out["interceptions_tier_z"] = _interceptions_tier_z(df)
    out["completed_passes_into_box_per_90"] = _completed_passes_into_box_per_90(df)
    out["card_rate_per_foul"] = _card_rate_per_foul(df)
    out["offensive_duels_won_per_90"] = _offensive_duels_won_per_90(df)
    out["carry_to_pass_ratio"] = _carry_to_pass_ratio(df)
    return out