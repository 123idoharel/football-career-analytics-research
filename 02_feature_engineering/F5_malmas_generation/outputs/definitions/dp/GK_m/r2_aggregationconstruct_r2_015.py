def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(num, den):
    den_valid = den.where(den > 0)
    return num / den_valid


def _vertical_pass_share_s1(df):
    vert = _get_numeric(df, "Vertical passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    return _safe_divide(vert, passes).rename("vertical_pass_share_s1")


def _minutes_per_appearance_s1(df):
    minutes = _get_numeric(df, "minutes_s1")
    matches = _get_numeric(df, "matches_s1")
    return _safe_divide(minutes, matches).rename("minutes_per_appearance_s1")


def _club_tier_step_into_club(df):
    tier_d = _get_numeric(df, "club_tier_d")
    tier_s1 = _get_numeric(df, "club_tier_s1")
    return (tier_d - tier_s1).rename("club_tier_step_into_club")


def _passes_per_90_recent_vs_history(df):
    s1 = _get_numeric(df, "Passes per 90_s1")
    older = pd.concat(
        [_get_numeric(df, f"Passes per 90_s{k}") for k in range(2, 6)],
        axis=1,
    )
    older_mean = older.mean(axis=1, skipna=True)
    result = s1 - older_mean
    result = result.where(s1.notna() & older.notna().any(axis=1))
    return result.rename("passes_per_90_recent_vs_history")


def _injury_days_recency_weighted(df):
    cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    vals = pd.concat([_get_numeric(df, c) for c in cols], axis=1)
    vals.columns = cols
    weights = np.array([0.6 ** (k - 1) for k in range(1, 6)], dtype="float64")
    mask = vals.notna().astype("float64")
    num = (vals.fillna(0.0) * weights).sum(axis=1)
    den = (mask * weights).sum(axis=1)
    result = _safe_divide(num, den)
    return result.rename("injury_days_recency_weighted")


def _injury_concentration_s1(df):
    inj_max = _get_numeric(df, "inj_max_days_s1")
    inj_days = _get_numeric(df, "inj_days_out_s1")
    result = _safe_divide(inj_max, inj_days)
    result = result.where(inj_max.notna())
    return result.rename("injury_concentration_s1")


def _last_fee_to_season_value_ratio_s1(df):
    fee = _get_numeric(df, "tm_prior_last_paid_fee_eur_s1")
    mv = _get_numeric(df, "mv_season_start_eur_s1")
    return _safe_divide(fee, mv).rename("last_fee_to_season_value_ratio_s1")


def derive_features(df):
    feature_series = [
        _vertical_pass_share_s1(df),
        _minutes_per_appearance_s1(df),
        _club_tier_step_into_club(df),
        _passes_per_90_recent_vs_history(df),
        _injury_days_recency_weighted(df),
        _injury_concentration_s1(df),
        _last_fee_to_season_value_ratio_s1(df),
    ]
    out = pd.concat(feature_series, axis=1)
    out.index = df.index
    return out