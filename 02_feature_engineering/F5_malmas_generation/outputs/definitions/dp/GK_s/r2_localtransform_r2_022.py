def _col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _peer_deviation(df, value_name, group_name):
    if value_name not in df.columns or group_name not in df.columns:
        return _nan_series(df)
    x = _col(df, value_name)
    grp = df[group_name]
    peer_mean = x.groupby(grp).transform("mean")
    return x - peer_mean


def _prevented_goals_vs_club_tier_peers(df):
    return _peer_deviation(df, "Prevented goals per 90", "club_tier")


def _tier_step_x_starter_share(df):
    cols = ["tier", "tier_d", "minutes", "matches"]
    if any(c not in df.columns for c in cols):
        return _nan_series(df)
    tier = _col(df, "tier")
    tier_d = _col(df, "tier_d")
    minutes = _col(df, "minutes")
    matches = _col(df, "matches")
    step = tier_d - tier
    share = minutes / (matches.where(matches > 0) * 90)
    return step * share


def _injury_days_per_appearance(df):
    if "inj_days_out" not in df.columns or "matches" not in df.columns:
        return _nan_series(df)
    inj = _col(df, "inj_days_out")
    matches = _col(df, "matches")
    return inj / matches.where(matches > 0)


def _shots_against_vs_club_tier_peers(df):
    return _peer_deviation(df, "Shots against per 90", "club_tier")


def _aerial_duels_won_per_90(df):
    if "Aerial duels per 90" not in df.columns or "Aerial duels won, %" not in df.columns:
        return _nan_series(df)
    per90 = _col(df, "Aerial duels per 90")
    pct = _col(df, "Aerial duels won, %")
    return per90 * pct / 100


def _exits_share_of_defensive_actions(df):
    if "Exits per 90" not in df.columns or "Successful defensive actions per 90" not in df.columns:
        return _nan_series(df)
    exits = _col(df, "Exits per 90")
    sda = _col(df, "Successful defensive actions per 90")
    return exits / sda.where(sda > 0)


def _completed_passes_per_90(df):
    if "Passes per 90" not in df.columns or "Accurate passes, %" not in df.columns:
        return _nan_series(df)
    passes = _col(df, "Passes per 90")
    acc = _col(df, "Accurate passes, %")
    return passes * acc / 100


def _short_pass_error_rate_log(df):
    if "Accurate short / medium passes, %" not in df.columns:
        return _nan_series(df)
    acc = _col(df, "Accurate short / medium passes, %")
    error_rate = (100 - acc).where(acc.between(0, 100))
    return np.log1p(error_rate)


def _injury_burden_band(df):
    res = pd.Series(np.nan, index=df.index, dtype=object)
    if "inj_max_days" not in df.columns:
        return res
    s = _col(df, "inj_max_days")
    res[s == 0] = "none"
    res[(s > 0) & (s <= 30)] = "short"
    res[s > 30] = "long"
    return res


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["prevented_goals_vs_club_tier_peers"] = _prevented_goals_vs_club_tier_peers(df)
    out["tier_step_x_starter_share"] = _tier_step_x_starter_share(df)
    out["injury_days_per_appearance"] = _injury_days_per_appearance(df)
    out["shots_against_vs_club_tier_peers"] = _shots_against_vs_club_tier_peers(df)
    out["aerial_duels_won_per_90"] = _aerial_duels_won_per_90(df)
    out["exits_share_of_defensive_actions"] = _exits_share_of_defensive_actions(df)
    out["completed_passes_per_90"] = _completed_passes_per_90(df)
    out["short_pass_error_rate_log"] = _short_pass_error_rate_log(df)
    out["injury_burden_band"] = _injury_burden_band(df)
    return out