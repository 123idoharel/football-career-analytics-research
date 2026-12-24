def _get_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _slot_matrix(df, base, n_slots=5):
    cols = [f"{base}_s{k}" for k in range(1, n_slots + 1)]
    return np.column_stack([_get_series(df, c).to_numpy() for c in cols])


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def _derive_def_duel_won_trend_slope(df):
    base = "Defensive duels won, %"
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return out
    Y = _slot_matrix(df, base)
    x = np.arange(1, 6, dtype="float64")
    for i in range(Y.shape[0]):
        y = Y[i]
        m = ~np.isnan(y)
        if m.sum() < 2:
            continue
        xs, ys = x[m], y[m]
        xbar, ybar = xs.mean(), ys.mean()
        denom = np.sum((xs - xbar) ** 2)
        if denom == 0:
            continue
        out.iloc[i] = np.sum((xs - xbar) * (ys - ybar)) / denom
    return out


def _derive_def_actions_per90_cv(df):
    base = "Successful defensive actions per 90"
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return out
    Y = _slot_matrix(df, base)
    for i in range(Y.shape[0]):
        y = Y[i]
        y = y[~np.isnan(y)]
        if y.size < 2:
            continue
        mu = y.mean()
        if mu == 0:
            continue
        out.iloc[i] = np.std(y, ddof=0) / mu
    return out


def _derive_tier_step_on_move(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, ["tier_d", "tier_s1"]):
        return out
    out = _get_series(df, "tier_d") - _get_series(df, "tier_s1")
    return out


def _derive_starter_season_share(df):
    base = "minutes"
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return out
    Y = _slot_matrix(df, base)
    for i in range(Y.shape[0]):
        y = Y[i]
        obs = ~np.isnan(y)
        n_obs = obs.sum()
        if n_obs == 0:
            continue
        out.iloc[i] = np.sum(y[obs] > 900) / n_obs
    return out


def _derive_injury_impaired_season_share(df):
    base = "inj_days_out"
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return out
    Y = _slot_matrix(df, base)
    for i in range(Y.shape[0]):
        y = Y[i]
        obs = ~np.isnan(y)
        n_obs = obs.sum()
        if n_obs == 0:
            continue
        out.iloc[i] = np.sum(y[obs] >= 60) / n_obs
    return out


def _derive_padj_interceptions_peak_ratio(df):
    base = "PAdj Interceptions"
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return out
    Y = _slot_matrix(df, base)
    s1 = Y[:, 0]
    with np.errstate(all="ignore"):
        mx = np.nanmax(np.where(np.isnan(Y), np.nan, Y), axis=1)
        ratio = np.where((mx == 0) | np.isnan(mx) | np.isnan(s1), np.nan, s1 / mx)
    return pd.Series(ratio, index=df.index, dtype="float64")


def _derive_aerial_wins_per90_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, ["Aerial duels per 90_s1", "Aerial duels won, %_s1"]):
        return out
    return _get_series(df, "Aerial duels per 90_s1") * _get_series(df, "Aerial duels won, %_s1") / 100.0


def _derive_successful_progressive_passes_per90_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, ["Progressive passes per 90_s1", "Accurate progressive passes, %_s1"]):
        return out
    return _get_series(df, "Progressive passes per 90_s1") * _get_series(df, "Accurate progressive passes, %_s1") / 100.0


def _derive_yellow_cards_per_foul_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if _check_columns(df, ["Yellow cards per 90_s1", "Fouls per 90_s1"]):
        return out
    yc = _get_series(df, "Yellow cards per 90_s1")
    fouls = _get_series(df, "Fouls per 90_s1")
    denom = fouls.where(fouls != 0)
    return yc / denom


def derive_features(df):
    features = {
        "def_duel_won_trend_slope": _derive_def_duel_won_trend_slope(df),
        "def_actions_per90_cv": _derive_def_actions_per90_cv(df),
        "tier_step_on_move": _derive_tier_step_on_move(df),
        "starter_season_share": _derive_starter_season_share(df),
        "injury_impaired_season_share": _derive_injury_impaired_season_share(df),
        "padj_interceptions_peak_ratio": _derive_padj_interceptions_peak_ratio(df),
        "aerial_wins_per90_s1": _derive_aerial_wins_per90_s1(df),
        "successful_progressive_passes_per90_s1": _derive_successful_progressive_passes_per90_s1(df),
        "yellow_cards_per_foul_s1": _derive_yellow_cards_per_foul_s1(df),
    }
    result = pd.DataFrame(
        {name: pd.Series(val, index=df.index, dtype="float64") for name, val in features.items()},
        index=df.index,
    )
    return result