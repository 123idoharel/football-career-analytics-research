def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _prevented_goals_vs_club_tier_peers(df):
    required = ["Prevented goals per 90", "club_tier"]
    if not _has_cols(df, required):
        return _nan_series(df)
    x = _num(df, "Prevented goals per 90")
    peer_mean = x.groupby(df["club_tier"]).transform("mean")
    return x - peer_mean


def _tier_step_x_starter_share(df):
    required = ["tier", "tier_d", "minutes", "matches"]
    if not _has_cols(df, required):
        return _nan_series(df)
    tier = _num(df, "tier")
    tier_d = _num(df, "tier_d")
    minutes = _num(df, "minutes")
    matches = _num(df, "matches")
    step = tier_d - tier
    denom = matches.where(matches > 0) * 90
    share = minutes / denom
    return step * share


def _injury_days_per_appearance(df):
    required = ["inj_days_out", "matches"]
    if not _has_cols(df, required):
        return _nan_series(df)
    inj = _num(df, "inj_days_out")
    matches = _num(df, "matches")
    return inj / matches.where(matches > 0)


def _shots_against_vs_club_tier_peers(df):
    required = ["Shots against per 90", "club_tier"]
    if not _has_cols(df, required):
        return _nan_series(df)
    x = _num(df, "Shots against per 90")
    peer_mean = x.groupby(df["club_tier"]).transform("mean")
    return x - peer_mean


def _aerial_duels_won_per_90(df):
    required = ["Aerial duels per 90", "Aerial duels won, %"]
    if not _has_cols(df, required):
        return _nan_series(df)
    per90 = _num(df, "Aerial duels per 90")
    pct = _num(df, "Aerial duels won, %")
    return per90 * pct / 100


def _exits_share_of_defensive_actions(df):
    required = ["Exits per 90", "Successful defensive actions per 90"]
    if not _has_cols(df, required):
        return _nan_series(df)
    exits = _num(df, "Exits per 90")
    sda = _num(df, "Successful defensive actions per 90")
    return exits / sda.where(sda > 0)


def _completed_passes_per_90(df):
    required = ["Passes per 90", "Accurate passes, %"]
    if not _has_cols(df, required):
        return _nan_series(df)
    passes = _num(df, "Passes per 90")
    acc = _num(df, "Accurate passes, %")
    return passes * acc / 100


def _short_pass_error_rate_log(df):
    required = ["Accurate short / medium passes, %"]
    if not _has_cols(df, required):
        return _nan_series(df)
    acc = _num(df, "Accurate short / medium passes, %")
    valid = acc.between(0, 100)
    error_rate = (100 - acc).where(valid)
    return np.log1p(error_rate)


def _injury_burden_band(df):
    required = ["inj_max_days"]
    res = pd.Series(np.nan, index=df.index, dtype=object)
    if not _has_cols(df, required):
        return res
    s = _num(df, "inj_max_days")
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