SLOTS = (1, 2, 3, 4, 5)


def _slot_series(df, base, k):
    col = f"{base}_s{k}"
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, base):
    cols = [_slot_series(df, base, k) for k in SLOTS]
    mat = pd.concat(cols, axis=1)
    mat.columns = list(SLOTS)
    return mat


def _base_present(df, base):
    return any(f"{base}_s{k}" in df.columns for k in SLOTS)


def _finishing_overperformance_observed_mean(df):
    G = _slot_matrix(df, "Goals per 90")
    X = _slot_matrix(df, "xG per 90")
    mask = G.notna() & X.notna()
    diff = (G - X).where(mask)
    return diff.mean(axis=1, skipna=True)


def _minutes_weighted_xg_per90_career(df):
    M = _slot_matrix(df, "minutes")
    X = _slot_matrix(df, "xG per 90")
    mask = M.notna() & X.notna()
    num = (X * M).where(mask).sum(axis=1, min_count=1)
    den = M.where(mask).sum(axis=1, min_count=1)
    return num / den.replace(0, np.nan)


def _progressive_pass_share_pooled(df):
    P = _slot_matrix(df, "Progressive passes per 90")
    Q = _slot_matrix(df, "Passes per 90")
    mask = P.notna() & Q.notna()
    num = P.where(mask).sum(axis=1, min_count=1)
    den = Q.where(mask).sum(axis=1, min_count=1)
    return num / den.replace(0, np.nan)


def _aerial_duels_won_per90_pooled(df):
    A = _slot_matrix(df, "Aerial duels per 90")
    W = _slot_matrix(df, "Aerial duels won, %")
    mask = A.notna() & W.notna()
    vals = (A * W / 100.0).where(mask)
    count = mask.sum(axis=1)
    return vals.sum(axis=1, min_count=1) / count.replace(0, np.nan)


def _offensive_duel_win_momentum_vs_history(df):
    O = _slot_matrix(df, "Offensive duels won, %")
    s1 = O[1]
    prior = O[[2, 3, 4, 5]]
    prior_mean = prior.mean(axis=1, skipna=True)
    has_prior = prior.notna().sum(axis=1) >= 1
    res = s1 - prior_mean
    return res.where(s1.notna() & has_prior)


def _club_tier_change_recent_vs_oldest(df):
    T = _slot_matrix(df, "club_tier")
    s1 = T[1]
    oldest = T.ffill(axis=1).iloc[:, -1]
    enough = T.notna().sum(axis=1) >= 2
    res = s1 - oldest
    return res.where(s1.notna() & enough & oldest.notna())


def _tier_weighted_attacking_actions_observed_mean(df):
    S = _slot_matrix(df, "Successful attacking actions per 90")
    T = _slot_matrix(df, "tier")
    mask = S.notna() & T.notna()
    vals = (S * (9 - T)).where(mask)
    return vals.mean(axis=1, skipna=True)


def _xg_per_shot_s1(df):
    X1 = _slot_series(df, "xG per 90", 1)
    Sh1 = _slot_series(df, "Shots per 90", 1)
    den = Sh1.where(Sh1 > 0)
    return (X1 / den).where(X1.notna())


def _interception_volatility_adjusted(df):
    V = _slot_matrix(df, "PAdj Interceptions")
    count = V.notna().sum(axis=1)
    mean = V.mean(axis=1, skipna=True)
    std = V.std(axis=1, ddof=0, skipna=True)
    mean_pos = mean.where(mean > 0)
    res = std / mean_pos
    return res.where(count >= 2)


_FEATURE_SPECS = [
    (
        "finishing_overperformance_observed_mean",
        ["Goals per 90", "xG per 90"],
        _finishing_overperformance_observed_mean,
    ),
    (
        "minutes_weighted_xg_per90_career",
        ["minutes", "xG per 90"],
        _minutes_weighted_xg_per90_career,
    ),
    (
        "progressive_pass_share_pooled",
        ["Progressive passes per 90", "Passes per 90"],
        _progressive_pass_share_pooled,
    ),
    (
        "aerial_duels_won_per90_pooled",
        ["Aerial duels per 90", "Aerial duels won, %"],
        _aerial_duels_won_per90_pooled,
    ),
    (
        "offensive_duel_win_momentum_vs_history",
        ["Offensive duels won, %"],
        _offensive_duel_win_momentum_vs_history,
    ),
    (
        "club_tier_change_recent_vs_oldest",
        ["club_tier"],
        _club_tier_change_recent_vs_oldest,
    ),
    (
        "tier_weighted_attacking_actions_observed_mean",
        ["Successful attacking actions per 90", "tier"],
        _tier_weighted_attacking_actions_observed_mean,
    ),
    (
        "xg_per_shot_s1",
        ["xG per 90", "Shots per 90"],
        _xg_per_shot_s1,
    ),
    (
        "interception_volatility_adjusted",
        ["PAdj Interceptions"],
        _interception_volatility_adjusted,
    ),
]


def derive_features(df):
    out = {}
    for name, base_cols, func in _FEATURE_SPECS:
        if all(_base_present(df, b) for b in base_cols):
            result = func(df)
            out[name] = pd.Series(result, index=df.index, dtype=float)
        else:
            out[name] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(out, index=df.index)