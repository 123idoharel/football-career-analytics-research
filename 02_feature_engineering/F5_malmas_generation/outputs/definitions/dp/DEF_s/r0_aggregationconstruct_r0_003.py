def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    # Denominators that are not strictly positive (or are NaN) become NaN,
    # so the division yields NaN instead of inf or a zero-division error.
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Interceptions per 90 relative to tier mean
    name = "interceptions_per90_vs_tier_mean"
    ipn = _numeric_column(df, "Interceptions per 90")
    tier = df["tier"] if "tier" in df.columns else None
    if ipn is None or tier is None:
        out[name] = _nan_series(df)
    else:
        tier_mean = ipn.groupby(tier).transform("mean")
        out[name] = ipn - tier_mean

    # 2. Reading vs committing share
    name = "reading_vs_committing_share"
    str_ = _numeric_column(df, "Sliding tackles per 90")
    if ipn is None or str_ is None:
        out[name] = _nan_series(df)
    else:
        den = ipn + str_
        out[name] = _safe_divide(ipn, den.where(den > 0))

    # 3. Successful progressive passes per 90
    name = "successful_progressive_passes_per90"
    ppp = _numeric_column(df, "Progressive passes per 90")
    app = _numeric_column(df, "Accurate progressive passes, %")
    if ppp is None or app is None:
        out[name] = _nan_series(df)
    else:
        out[name] = ppp * app / 100

    # 4. Fouls per defensive duel
    name = "fouls_per_defensive_duel"
    fouls = _numeric_column(df, "Fouls per 90")
    dd = _numeric_column(df, "Defensive duels per 90")
    if fouls is None or dd is None:
        out[name] = _nan_series(df)
    else:
        out[name] = _safe_divide(fouls, dd)

    # 5. Defensive duel workload total
    name = "defensive_duel_workload_total"
    minutes = _numeric_column(df, "minutes")
    if dd is None or minutes is None:
        out[name] = _nan_series(df)
    else:
        out[name] = dd * minutes / 90

    # 6. Minutes per appearance
    name = "minutes_per_appearance"
    matches = _numeric_column(df, "matches")
    if minutes is None or matches is None:
        out[name] = _nan_series(df)
    else:
        out[name] = _safe_divide(minutes, matches)

    # 7. League tier move delta
    name = "league_tier_move_delta"
    tier_num = _numeric_column(df, "tier")
    tier_d = _numeric_column(df, "tier_d")
    if tier_num is None or tier_d is None:
        out[name] = _nan_series(df)
    else:
        out[name] = tier_d - tier_num

    # 8. Club tier move delta
    name = "club_tier_move_delta"
    club_tier = _numeric_column(df, "club_tier")
    club_tier_d = _numeric_column(df, "club_tier_d")
    if club_tier is None or club_tier_d is None:
        out[name] = _nan_series(df)
    else:
        out[name] = club_tier_d - club_tier

    # 9. Market value momentum
    name = "market_value_momentum"
    mv_pre = _numeric_column(df, "mv_pre_transfer_eur")
    mv_start = _numeric_column(df, "mv_season_start_eur")
    if mv_pre is None or mv_start is None:
        out[name] = _nan_series(df)
    else:
        out[name] = _safe_divide(mv_pre, mv_start)

    # 10. Aerial duels won per 90
    name = "aerial_duels_won_per90"
    aer = _numeric_column(df, "Aerial duels per 90")
    aer_pct = _numeric_column(df, "Aerial duels won, %")
    if aer is None or aer_pct is None:
        out[name] = _nan_series(df)
    else:
        out[name] = aer * aer_pct / 100

    return out