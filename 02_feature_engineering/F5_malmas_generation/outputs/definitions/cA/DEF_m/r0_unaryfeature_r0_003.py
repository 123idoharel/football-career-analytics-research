def _stem(base):
    return base[:-3] if base.endswith("_s1") else base


def _slot_matrix(df, base):
    stem = _stem(base)
    data = {}
    for k in range(1, 6):
        col = f"{stem}_s{k}"
        if col in df.columns:
            data[k] = pd.to_numeric(df[col], errors="coerce")
        else:
            data[k] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(data, index=df.index, columns=range(1, 6)).astype(float)


def _base_exists(df, base):
    stem = _stem(base)
    return any(f"{stem}_s{k}" in df.columns for k in range(1, 6))


def _observed_mean(Y):
    return Y.mean(axis=1, skipna=True)


def _observed_std(Y):
    return Y.std(axis=1, skipna=True, ddof=1)


def _observed_min(Y):
    return Y.min(axis=1, skipna=True)


def _ls_slope(Y):
    # season index = -k, so positive slope means improvement toward s1
    slots = list(Y.columns)
    x = pd.DataFrame(
        np.broadcast_to(np.array([-float(k) for k in slots]), Y.shape),
        index=Y.index,
        columns=Y.columns,
    )
    M = Y.notna().astype(float)
    Yf = Y.fillna(0.0)
    n = M.sum(axis=1)
    sx = (x * M).sum(axis=1)
    sy = Yf.sum(axis=1)
    sxy = (x * Yf).sum(axis=1)
    sxx = (x * x * M).sum(axis=1)
    num = n * sxy - sx * sy
    den = n * sxx - sx * sx
    den = den.where(den != 0)
    slope = num / den
    return slope.where(n >= 2)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def derive_features(df):
    out = {}

    # Defensive duels won, %
    base = "Defensive duels won, %"
    if _base_exists(df, base):
        Y = _slot_matrix(df, base)
        out["defensive_duel_win_rate_observed_mean"] = _observed_mean(Y)
        out["defensive_duel_win_rate_trend_slope"] = _ls_slope(Y)
        out["defensive_duel_win_rate_consistency_std"] = _observed_std(Y)
    else:
        out["defensive_duel_win_rate_observed_mean"] = _nan_series(df)
        out["defensive_duel_win_rate_trend_slope"] = _nan_series(df)
        out["defensive_duel_win_rate_consistency_std"] = _nan_series(df)

    # tier
    base = "tier_s1"
    if _base_exists(df, base):
        Y = _slot_matrix(df, base)
        out["best_league_tier_reached"] = _observed_min(Y)
    else:
        out["best_league_tier_reached"] = _nan_series(df)

    # market value
    base = "mv_start_eur_s1"
    if _base_exists(df, base):
        Y = _slot_matrix(df, base)
        s1 = Y[1].where(Y[1] > 0)
        out["log10_market_value_start_s1"] = np.log10(s1)

        bad = (Y.notna() & (Y <= 0)).any(axis=1)
        Ypos = Y.where(Y > 0)
        Ylog = np.log10(Ypos)
        slope = _ls_slope(Ylog)
        out["log10_market_value_growth_slope"] = slope.where(~bad)
    else:
        out["log10_market_value_start_s1"] = _nan_series(df)
        out["log10_market_value_growth_slope"] = _nan_series(df)

    # injuries
    base = "inj_days_out_s1"
    if _base_exists(df, base):
        out["injury_days_out_observed_mean"] = _observed_mean(_slot_matrix(df, base))
    else:
        out["injury_days_out_observed_mean"] = _nan_series(df)

    # minutes
    base = "minutes_s1"
    if _base_exists(df, base):
        out["league_minutes_observed_mean"] = _observed_mean(_slot_matrix(df, base))
    else:
        out["league_minutes_observed_mean"] = _nan_series(df)

    # Aerial duels won, %
    base = "Aerial duels won, %"
    if _base_exists(df, base):
        out["aerial_duel_win_rate_observed_mean"] = _observed_mean(_slot_matrix(df, base))
    else:
        out["aerial_duel_win_rate_observed_mean"] = _nan_series(df)

    # Interceptions per 90
    base = "Interceptions per 90_s1"
    if _base_exists(df, base):
        out["interceptions_per90_trend_slope"] = _ls_slope(_slot_matrix(df, base))
    else:
        out["interceptions_per90_trend_slope"] = _nan_series(df)

    # Progressive passes per 90
    base = "Progressive passes per 90_s1"
    if _base_exists(df, base):
        out["progressive_passes_per90_observed_mean"] = _observed_mean(_slot_matrix(df, base))
    else:
        out["progressive_passes_per90_observed_mean"] = _nan_series(df)

    return pd.DataFrame(out, index=df.index)