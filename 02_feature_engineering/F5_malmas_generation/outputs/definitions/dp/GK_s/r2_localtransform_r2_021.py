def _norm(s):
    return " ".join(str(s).strip().lower().split())


def _resolve(df, name):
    if name in df.columns:
        return name
    target = _norm(name)
    for c in df.columns:
        if _norm(c) == target:
            return c
    return None


def _get(df, name):
    col = _resolve(df, name)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _peer_deviation(df, value_name, group_name):
    x = _get(df, value_name)
    g_col = _resolve(df, group_name)
    if x is None or g_col is None:
        return _nan_series(df)
    peer_mean = x.groupby(df[g_col]).transform("mean")
    return x - peer_mean


def _prevented_goals_vs_club_tier_peers(df):
    return _peer_deviation(df, "Prevented goals per 90", "club_tier")


def _tier_step_x_starter_share(df):
    tier = _get(df, "tier")
    tier_d = _get(df, "tier_d")
    minutes = _get(df, "minutes")
    matches = _get(df, "matches")
    if any(v is None for v in (tier, tier_d, minutes, matches)):
        return _nan_series(df)
    step = tier_d - tier
    share = minutes / (matches.where(matches > 0) * 90)
    return step * share


def _injury_days_per_appearance(df):
    inj = _get(df, "inj_days_out")
    matches = _get(df, "matches")
    if inj is None or matches is None:
        return _nan_series(df)
    return inj / matches.where(matches > 0)


def _shots_against_vs_club_tier_peers(df):
    return _peer_deviation(df, "Shots against per 90", "club_tier")


def _aerial_duels_won_per_90(df):
    per90 = _get(df, "Aerial duels per 90")
    pct = _get(df, "Aerial duels won, %")
    if per90 is None or pct is None:
        return _nan_series(df)
    return per90 * pct / 100


def _exits_share_of_defensive_actions(df):
    exits = _get(df, "Exits per 90")
    sda = _get(df, "Successful defensive actions per 90")
    if exits is None or sda is None:
        return _nan_series(df)
    return exits / sda.where(sda > 0)


def _completed_passes_per_90(df):
    passes = _get(df, "Passes per 90")
    acc = _get(df, "Accurate passes, %")
    if passes is None or acc is None:
        return _nan_series(df)
    return passes * acc / 100


def _short_pass_error_rate_log(df):
    acc = _get(df, "Accurate short / medium passes, %")
    if acc is None:
        return _nan_series(df)
    error_rate = (100 - acc).where(acc.between(0, 100))
    return np.log1p(error_rate)


def _injury_burden_band(df):
    res = pd.Series(np.nan, index=df.index, dtype=object)
    s = _get(df, "inj_max_days")
    if s is None:
        return res
    res.loc[s == 0] = "none"
    res.loc[(s > 0) & (s <= 30)] = "short"
    res.loc[s > 30] = "long"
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