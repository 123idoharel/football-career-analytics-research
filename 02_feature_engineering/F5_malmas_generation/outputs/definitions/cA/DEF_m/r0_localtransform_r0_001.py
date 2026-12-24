def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix, slots=(1, 2, 3, 4, 5), suffix=""):
    cols = {}
    for k in slots:
        cols[k] = _numeric_col(df, f"{prefix}_s{k}{suffix}" if suffix == "" else f"{prefix}_s{k}")
    return pd.DataFrame(cols, index=df.index)


def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _defensive_duel_win_trend(df):
    col = "Defensive duels won, %"
    if not _has_all(df, [f"{col}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    m = _slot_matrix(df, col)
    observed = m.notna()
    n = observed.sum(axis=1).astype(float)
    t = pd.DataFrame({k: float(-k) for k in m.columns}, index=df.index)
    y = m.where(observed)
    tz = t.where(observed)
    S_t = tz.sum(axis=1)
    S_y = y.sum(axis=1)
    S_ty = (tz * y).sum(axis=1)
    S_tt = (tz * tz).sum(axis=1)
    denom = n * S_tt - S_t * S_t
    valid = (n >= 2) & (denom.abs() > 0)
    slope = pd.Series(np.nan, index=df.index, dtype=float)
    slope[valid] = ((n * S_ty - S_t * S_y) / denom)[valid]
    return slope


def _aerial_duels_won_per_90(df):
    vol = _numeric_col(df, "Aerial duels per 90_s1")
    pct = _numeric_col(df, "Aerial duels won, %_s1")
    return vol * pct / 100.0


def _successful_progressive_passes_per_90(df):
    vol = _numeric_col(df, "Progressive passes per 90_s1")
    pct = _numeric_col(df, "Accurate progressive passes, %_s1")
    return vol * pct / 100.0


def _interception_share_of_defensive_actions(df):
    num = _numeric_col(df, "PAdj Interceptions_s1")
    den = _numeric_col(df, "Successful defensive actions per 90_s1")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = num.notna() & den.notna() & (den != 0)
    out[valid] = (num / den)[valid]
    return out


def _career_minutes_observed(df):
    m = _slot_matrix(df, "minutes")
    return m.sum(axis=1, min_count=1)


def _share_of_seasons_full_workload(df):
    m = _slot_matrix(df, "minutes")
    observed = m.notna().sum(axis=1)
    full = (m >= 1500).sum(axis=1)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = observed > 0
    out[valid] = (full[valid] / observed[valid]).astype(float)
    return out


def _injury_days_per_observed_season(df):
    m = _slot_matrix(df, "inj_days_out")
    return m.mean(axis=1, skipna=True)


def _defensive_duel_win_consistency(df):
    col = "Defensive duels won, %"
    if not _has_all(df, [f"{col}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    m = _slot_matrix(df, col)
    n = m.notna().sum(axis=1)
    mean = m.mean(axis=1, skipna=True)
    sq_dev = (m.sub(mean, axis=0)) ** 2
    var = sq_dev.sum(axis=1, skipna=True) / n.where(n > 0)
    std = np.sqrt(var)
    std[n < 2] = np.nan
    return std.astype(float)


def _market_value_momentum_s1(df):
    end = _numeric_col(df, "mv_end_eur_s1")
    start = _numeric_col(df, "mv_start_eur_s1")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = end.notna() & start.notna() & (start > 0)
    out[valid] = (end / start)[valid]
    return out


def _league_tier_step_s2_to_s1(df):
    t1 = _numeric_col(df, "tier_s1")
    t2 = _numeric_col(df, "tier_s2")
    return t2 - t1


def build_derived_features(df):
    feature_funcs = {
        "defensive_duel_win_trend": _defensive_duel_win_trend,
        "aerial_duels_won_per_90": _aerial_duels_won_per_90,
        "successful_progressive_passes_per_90": _successful_progressive_passes_per_90,
        "interception_share_of_defensive_actions": _interception_share_of_defensive_actions,
        "career_minutes_observed": _career_minutes_observed,
        "share_of_seasons_full_workload": _share_of_seasons_full_workload,
        "injury_days_per_observed_season": _injury_days_per_observed_season,
        "defensive_duel_win_consistency": _defensive_duel_win_consistency,
        "market_value_momentum_s1": _market_value_momentum_s1,
        "league_tier_step_s2_to_s1": _league_tier_step_s2_to_s1,
    }
    result = pd.DataFrame(index=df.index)
    for name, func in feature_funcs.items():
        result[name] = func(df).astype(float)
    return result