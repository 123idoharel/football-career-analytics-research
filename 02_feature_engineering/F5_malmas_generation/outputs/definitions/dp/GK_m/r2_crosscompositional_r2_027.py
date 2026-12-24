def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _missing_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _competitive_step_tier_change(df):
    s1 = _get_numeric(df, "club_tier_s1")
    d = _get_numeric(df, "club_tier_d")
    if s1 is None or d is None:
        return _missing_series(df.index)
    return (s1 - d).rename("competitive_step_tier_change")


def _conceded_minus_xg_recency_weighted(df):
    n = len(df)
    num = np.zeros(n, dtype=float)
    den = np.zeros(n, dtype=float)
    any_pair = False
    for k in range(1, 6):
        c = _get_numeric(df, f"Conceded goals per 90_s{k}")
        x = _get_numeric(df, f"xG against per 90_s{k}")
        if c is None or x is None:
            continue
        any_pair = True
        d = (c - x).to_numpy(dtype=float)
        mask = ~np.isnan(d)
        w = 0.6 ** (k - 1)
        num += np.where(mask, w * np.where(mask, d, 0.0), 0.0)
        den += np.where(mask, w, 0.0)
    if not any_pair:
        return _missing_series(df.index).rename("conceded_minus_xg_recency_weighted")
    out = np.full(n, np.nan, dtype=float)
    np.divide(num, den, out=out, where=den > 0)
    return pd.Series(out, index=df.index, name="conceded_minus_xg_recency_weighted")


def _save_rate_recent_vs_history_contrast(df):
    s1 = _get_numeric(df, "Save rate, %_s1")
    older = [
        _get_numeric(df, f"Save rate, %_s{k}")
        for k in range(2, 6)
    ]
    older = [s for s in older if s is not None]
    if s1 is None or not older:
        return _missing_series(df.index).rename("save_rate_recent_vs_history_contrast")
    hist = pd.concat(older, axis=1).mean(axis=1, skipna=True)
    return (s1 - hist).rename("save_rate_recent_vs_history_contrast")


def _saves_per_90_s1(df):
    shots = _get_numeric(df, "Shots against per 90_s1")
    save = _get_numeric(df, "Save rate, %_s1")
    if shots is None or save is None:
        return _missing_series(df.index).rename("saves_per_90_s1")
    return (shots * save / 100.0).rename("saves_per_90_s1")


def _market_value_momentum_since_season_start(df):
    pre = _get_numeric(df, "mv_pre_transfer_eur")
    start = _get_numeric(df, "mv_season_start_eur_s1")
    if pre is None or start is None:
        return _missing_series(df.index).rename("market_value_momentum_since_season_start")
    valid_start = start.where(start > 0)
    return (pre / valid_start).rename("market_value_momentum_since_season_start")


def _successful_long_passes_per_90_s1(df):
    lp = _get_numeric(df, "Long passes per 90_s1")
    acc = _get_numeric(df, "Accurate long passes, %_s1")
    if lp is None or acc is None:
        return _missing_series(df.index).rename("successful_long_passes_per_90_s1")
    return (lp * acc / 100.0).rename("successful_long_passes_per_90_s1")


def _goals_conceded_per_shot_faced_s1(df):
    conceded = _get_numeric(df, "Conceded goals per 90_s1")
    shots = _get_numeric(df, "Shots against per 90_s1")
    if conceded is None or shots is None:
        return _missing_series(df.index).rename("goals_conceded_per_shot_faced_s1")
    valid_shots = shots.where(shots > 0)
    return (conceded / valid_shots).rename("goals_conceded_per_shot_faced_s1")


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["competitive_step_tier_change"] = _competitive_step_tier_change(df)
    out["conceded_minus_xg_recency_weighted"] = _conceded_minus_xg_recency_weighted(df)
    out["save_rate_recent_vs_history_contrast"] = _save_rate_recent_vs_history_contrast(df)
    out["saves_per_90_s1"] = _saves_per_90_s1(df)
    out["market_value_momentum_since_season_start"] = _market_value_momentum_since_season_start(df)
    out["successful_long_passes_per_90_s1"] = _successful_long_passes_per_90_s1(df)
    out["goals_conceded_per_shot_faced_s1"] = _goals_conceded_per_shot_faced_s1(df)
    return out