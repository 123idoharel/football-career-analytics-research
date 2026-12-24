def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, prefix, slots=(1, 2, 3, 4, 5)):
    return pd.DataFrame(
        {k: _numeric_col(df, f"{prefix}_s{k}") for k in slots},
        index=df.index,
    )


def _has_columns(df, required):
    return all(c in df.columns for c in required)


def _finishing_overperformance_mean(df):
    goals = _slot_frame(df, "Goals per 90")
    xg = _slot_frame(df, "xG per 90")
    diff = goals - xg
    # Only slots where both are observed contribute (diff is NaN otherwise)
    return diff.mean(axis=1, skipna=True)


def _xg_per90_trend_slope(df):
    xg = _slot_frame(df, "xG per 90").to_numpy(dtype=float)
    slots = np.array([1, 2, 3, 4, 5], dtype=float)
    x = -slots  # s1 (most recent) has the largest x
    mask = ~np.isnan(xg)
    n = mask.sum(axis=1)

    xm = np.where(mask, x, 0.0)
    x_mean = np.divide(xm.sum(axis=1), n, out=np.full(len(n), np.nan), where=n > 0)

    y0 = np.where(mask, xg, 0.0)
    y_mean = np.divide(y0.sum(axis=1), n, out=np.full(len(n), np.nan), where=n > 0)

    dx = x[None, :] - x_mean[:, None]
    dy = xg - y_mean[:, None]
    dx = np.where(mask, dx, 0.0)
    dy = np.where(mask, dy, 0.0)

    num = (dx * dy).sum(axis=1)
    den = (dx * dx).sum(axis=1)

    with np.errstate(divide="ignore", invalid="ignore"):
        slope = np.where((n >= 2) & (den > 0), num / den, np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _xA_per90_mean(df):
    xa = _slot_frame(df, "xA per 90")
    return xa.mean(axis=1, skipna=True)


def _playing_time_share(df):
    minutes = _slot_frame(df, "minutes")
    matches = _slot_frame(df, "matches")
    # Pool only over slots where both minutes and matches are observed
    valid = minutes.notna() & matches.notna()
    min_sum = minutes.where(valid).sum(axis=1, skipna=True)
    denom = (matches * 90).where(valid).sum(axis=1, skipna=True)
    result = min_sum / denom.replace(0, np.nan)
    return result.astype(float)


def _dribble_success_volatility(df):
    drib = _slot_frame(df, "Successful dribbles, %")
    # ddof=1 gives sample std; NaN when fewer than 2 observed slots
    return drib.std(axis=1, ddof=1, skipna=True)


def _league_tier_change_s2_to_s1(df):
    t1 = _numeric_col(df, "tier_s1")
    t2 = _numeric_col(df, "tier_s2")
    return t1 - t2


def _safe_log_ratio(num_series, den_series):
    num = num_series.where(num_series > 0)
    den = den_series.where(den_series > 0)
    ratio = num / den
    ratio = ratio.where(ratio > 0)
    return pd.Series(np.log(ratio.to_numpy(dtype=float)), index=num_series.index, dtype=float)


def _valuation_vs_career_peak_fee_log(df):
    mv = _numeric_col(df, "mv_season_end_eur_s1")
    fee = _numeric_col(df, "tm_prior_max_fee_eur_s1")
    return _safe_log_ratio(mv, fee)


def _in_season_valuation_log_change_s1(df):
    mv_end = _numeric_col(df, "mv_season_end_eur_s1")
    mv_start = _numeric_col(df, "mv_season_start_eur_s1")
    return _safe_log_ratio(mv_end, mv_start)


def create_derived_features(df):
    feature_requirements = {
        "finishing_overperformance_mean": (
            _finishing_overperformance_mean,
            [f"{p}_s{k}" for p in ("Goals per 90", "xG per 90") for k in range(1, 6)],
        ),
        "xG_per90_trend_slope": (
            _xg_per90_trend_slope,
            [f"xG per 90_s{k}" for k in range(1, 6)],
        ),
        "xA_per90_mean": (
            _xA_per90_mean,
            [f"xA per 90_s{k}" for k in range(1, 6)],
        ),
        "playing_time_share": (
            _playing_time_share,
            [f"{p}_s{k}" for p in ("minutes", "matches") for k in range(1, 6)],
        ),
        "dribble_success_volatility": (
            _dribble_success_volatility,
            [f"Successful dribbles, %_s{k}" for k in range(1, 6)],
        ),
        "league_tier_change_s2_to_s1": (
            _league_tier_change_s2_to_s1,
            ["tier_s1", "tier_s2"],
        ),
        "valuation_vs_career_peak_fee_log": (
            _valuation_vs_career_peak_fee_log,
            ["mv_season_end_eur_s1", "tm_prior_max_fee_eur_s1"],
        ),
        "in_season_valuation_log_change_s1": (
            _in_season_valuation_log_change_s1,
            ["mv_season_end_eur_s1", "mv_season_start_eur_s1"],
        ),
    }

    out = pd.DataFrame(index=df.index)
    for name, (func, required) in feature_requirements.items():
        if _has_columns(df, required):
            out[name] = func(df)
        else:
            out[name] = pd.Series(np.nan, index=df.index, dtype=float)

    return out[list(feature_requirements.keys())]