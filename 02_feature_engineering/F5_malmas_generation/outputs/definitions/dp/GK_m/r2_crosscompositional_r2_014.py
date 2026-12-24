def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_all_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numer, denom):
    numer = pd.to_numeric(numer, errors="coerce").astype(float)
    denom = pd.to_numeric(denom, errors="coerce").astype(float)
    valid = numer.notna() & denom.notna() & (denom != 0)
    out = pd.Series(np.nan, index=numer.index, dtype=float)
    out.loc[valid] = numer.loc[valid] / denom.loc[valid]
    return out


def _weighted_slot_mean(df, slot_cols, base_ratio=0.6):
    values = pd.DataFrame(
        {k: _get_numeric(df, c) for k, c in enumerate(slot_cols, start=1)},
        index=df.index,
    )
    weights = pd.Series({k: base_ratio ** (k - 1) for k in values.columns}, dtype=float)
    observed = values.notna()
    weighted_sum = (values.fillna(0.0) * weights).sum(axis=1)
    weight_total = (observed.astype(float) * weights).sum(axis=1)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = weight_total > 0
    out.loc[valid] = weighted_sum.loc[valid] / weight_total.loc[valid]
    return out


def _derive_club_level_step_s1(df):
    cols = ["club_tier_s1", "club_tier_d"]
    if not _has_all_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name="club_level_step_s1")
    s1 = _get_numeric(df, "club_tier_s1")
    d = _get_numeric(df, "club_tier_d")
    out = s1 - d
    return out.rename("club_level_step_s1")


def _derive_save_rate_recent_vs_history(df):
    cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    name = "save_rate_recent_vs_history"
    if not _has_all_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    s1 = _get_numeric(df, cols[0])
    older = pd.DataFrame({c: _get_numeric(df, c) for c in cols[1:]}, index=df.index)
    older_mean = older.mean(axis=1, skipna=True)
    has_older = older.notna().any(axis=1)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = s1.notna() & has_older
    out.loc[valid] = s1.loc[valid] - older_mean.loc[valid]
    return out.rename(name)


def _derive_valuation_momentum_s1(df):
    cols = ["mv_pre_transfer_eur", "mv_season_start_eur_s1"]
    name = "valuation_momentum_s1"
    if not _has_all_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    pre = _get_numeric(df, "mv_pre_transfer_eur")
    start = _get_numeric(df, "mv_season_start_eur_s1")
    start_valid = start.where(start > 0)
    out = _safe_divide(pre, start_valid)
    return out.rename(name)


def _derive_league_tier_step_s1(df):
    cols = ["tier_s1", "tier_d"]
    name = "league_tier_step_s1"
    if not _has_all_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    s1 = _get_numeric(df, "tier_s1")
    d = _get_numeric(df, "tier_d")
    return (s1 - d).rename(name)


def _derive_conceded_minus_xg_against_s1(df):
    cols = ["Conceded goals per 90_s1", "xG against per 90_s1"]
    name = "conceded_minus_xg_against_s1"
    if not _has_all_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    conceded = _get_numeric(df, "Conceded goals per 90_s1")
    xg = _get_numeric(df, "xG against per 90_s1")
    return (conceded - xg).rename(name)


def _derive_minutes_per_available_day_s1(df):
    cols = ["minutes_s1", "inj_days_out_s1"]
    name = "minutes_per_available_day_s1"
    if not _has_all_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    minutes = _get_numeric(df, "minutes_s1")
    inj = _get_numeric(df, "inj_days_out_s1")
    inj_capped = inj.clip(upper=365)
    denom = 365 - inj_capped
    denom = denom.where(denom > 0)
    out = _safe_divide(minutes, denom)
    return out.rename(name)


def _derive_aerial_duel_win_rate_recency_weighted(df):
    slot_cols = [f"Aerial duels won, %_s{k}" for k in range(1, 6)]
    name = "aerial_duel_win_rate_recency_weighted"
    if not _has_all_columns(df, slot_cols):
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    return _weighted_slot_mean(df, slot_cols, base_ratio=0.6).rename(name)


def derive_features(df):
    derived = [
        _derive_club_level_step_s1(df),
        _derive_save_rate_recent_vs_history(df),
        _derive_valuation_momentum_s1(df),
        _derive_league_tier_step_s1(df),
        _derive_conceded_minus_xg_against_s1(df),
        _derive_minutes_per_available_day_s1(df),
        _derive_aerial_duel_win_rate_recency_weighted(df),
    ]
    result = pd.concat(derived, axis=1)
    result.index = df.index
    return result