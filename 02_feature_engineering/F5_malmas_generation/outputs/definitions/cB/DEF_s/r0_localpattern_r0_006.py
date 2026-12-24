def _get_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _rank_in_tier_clubtier(df):
    base = "Defensive duels won, %"
    required = ["tier", "club_tier", base]
    if not all(c in df.columns for c in required):
        return _missing_series(df)
    values = pd.to_numeric(df[base], errors="coerce")
    tmp = pd.DataFrame(
        {"tier": df["tier"], "club_tier": df["club_tier"], "v": values},
        index=df.index,
    )
    ranked = tmp.groupby(["tier", "club_tier"], dropna=False)["v"].rank(pct=True)
    return ranked.where(values.notna()).astype("float64")


def _high_volume_high_success_flag(df):
    req = ["Defensive duels per 90", "Defensive duels won, %"]
    if not all(c in df.columns for c in req):
        return _missing_series(df)
    dpn = pd.to_numeric(df["Defensive duels per 90"], errors="coerce")
    win = pd.to_numeric(df["Defensive duels won, %"], errors="coerce")
    q_dpn = dpn.quantile(0.75)
    q_win = win.quantile(0.75)
    flag = ((dpn >= q_dpn) & (win >= q_win)).astype("float64")
    return flag.where(dpn.notna() & win.notna())


def _interception_share(df):
    req = ["PAdj Interceptions", "PAdj Sliding tackles"]
    if not all(c in df.columns for c in req):
        return _missing_series(df)
    inter = pd.to_numeric(df["PAdj Interceptions"], errors="coerce")
    slide = pd.to_numeric(df["PAdj Sliding tackles"], errors="coerce")
    denom = inter + slide
    return (inter / denom.where(denom > 0)).astype("float64")


def _smart_pass_presence(df):
    col = "Smart passes per 90"
    if col not in df.columns:
        return _missing_series(df)
    s = pd.to_numeric(df[col], errors="coerce")
    return (s > 0).astype("float64").where(s.notna())


def _fouls_per_duel(df):
    req = ["Fouls per 90", "Defensive duels per 90"]
    if not all(c in df.columns for c in req):
        return _missing_series(df)
    fouls = pd.to_numeric(df["Fouls per 90"], errors="coerce")
    duels = pd.to_numeric(df["Defensive duels per 90"], errors="coerce")
    return (fouls / duels.where(duels > 0)).astype("float64")


def _aerial_won_per_90(df):
    req = ["Aerial duels per 90", "Aerial duels won, %"]
    if not all(c in df.columns for c in req):
        return _missing_series(df)
    vol = pd.to_numeric(df["Aerial duels per 90"], errors="coerce")
    pct = pd.to_numeric(df["Aerial duels won, %"], errors="coerce")
    return (vol * pct / 100).astype("float64")


def _progressive_pass_share(df):
    req = ["Progressive passes per 90", "Passes per 90"]
    if not all(c in df.columns for c in req):
        return _missing_series(df)
    prog = pd.to_numeric(df["Progressive passes per 90"], errors="coerce")
    passes = pd.to_numeric(df["Passes per 90"], errors="coerce")
    return (prog / passes.where(passes > 0)).astype("float64")


def _long_injury_flag(df):
    col = "inj_max_days"
    if col not in df.columns:
        return _missing_series(df)
    s = pd.to_numeric(df[col], errors="coerce")
    return (s > 89).astype("float64").where(s.notna())


def _back_pass_lapse_flag(df):
    col = "Accurate back passes, %"
    if col not in df.columns:
        return _missing_series(df)
    s = pd.to_numeric(df[col], errors="coerce")
    return (s < 85.18).astype("float64").where(s.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["def_duel_win_pct_rank_in_tier_clubtier"] = _rank_in_tier_clubtier(df)
    out["high_volume_high_success_defender_flag"] = _high_volume_high_success_flag(df)
    out["interception_share_of_ball_winning"] = _interception_share(df)
    out["smart_pass_presence_flag"] = _smart_pass_presence(df)
    out["fouls_per_defensive_duel"] = _fouls_per_duel(df)
    out["aerial_duels_won_per_90"] = _aerial_won_per_90(df)
    out["progressive_pass_share"] = _progressive_pass_share(df)
    out["long_injury_spell_flag"] = _long_injury_flag(df)
    out["back_pass_composure_lapse_flag"] = _back_pass_lapse_flag(df)
    return out