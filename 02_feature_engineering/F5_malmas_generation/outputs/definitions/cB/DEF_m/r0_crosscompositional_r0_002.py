def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _missing_cols(df, cols):
    return [c for c in cols if c not in df.columns]


def _defensive_slots(df):
    cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    return pd.DataFrame({c: _num(df, c) for c in cols}, index=df.index)


def _duel_win_trend_slope(df):
    slots = _defensive_slots(df)
    M = slots.to_numpy(dtype=float)
    obs = ~np.isnan(M)
    x = -np.arange(1, 6, dtype=float)
    n = obs.sum(axis=1).astype(float)
    Sx = np.where(obs, x, 0.0).sum(axis=1)
    Sy = np.where(obs, M, 0.0).sum(axis=1)
    Sxy = np.where(obs, x * M, 0.0).sum(axis=1)
    Sxx = np.where(obs, x * x, 0.0).sum(axis=1)
    denom = n * Sxx - Sx ** 2
    slope = np.full(len(df), np.nan)
    valid = (n >= 2) & (denom != 0)
    slope[valid] = (n * Sxy - Sx * Sy)[valid] / denom[valid]
    return pd.Series(slope, index=df.index, dtype=float)


def _duel_win_consistency(df):
    slots = _defensive_slots(df)
    count = slots.notna().sum(axis=1)
    std = slots.std(axis=1, ddof=1)
    return std.where(count >= 2).astype(float)


def _duel_win_deviation(df):
    slots = _defensive_slots(df)
    count = slots.notna().sum(axis=1)
    m = slots.mean(axis=1)
    s1 = slots["Defensive duels won, %_s1"]
    result = s1 - m
    return result.where((count >= 2) & s1.notna()).astype(float)


def _successful_progressive_passes_p90(df):
    return _num(df, "Progressive passes per 90_s1") * _num(df, "Accurate progressive passes, %_s1") / 100.0


def _aerial_wins_p90(df):
    return _num(df, "Aerial duels per 90_s1") * _num(df, "Aerial duels won, %_s1") / 100.0


def _read_vs_commit_ratio(df):
    inter = _num(df, "Interceptions per 90_s1")
    slide = _num(df, "Sliding tackles per 90_s1")
    den = inter + slide
    den = den.where(den > 0)
    return inter / den


def _foul_rate_per_defensive_duel(df):
    fouls = _num(df, "Fouls per 90_s1")
    duels = _num(df, "Defensive duels per 90_s1")
    duels = duels.where(duels > 0)
    return fouls / duels


def _league_tier_step_up(df):
    return _num(df, "tier_s2") - _num(df, "tier_s1")


def _valuation_vs_career_peak_fee(df):
    mv = _num(df, "mv_start_eur_s1")
    fee = _num(df, "tm_prior_max_fee_eur_s1")
    fee = fee.where(fee > 0)
    return mv / fee


def _minutes_per_appearance(df):
    minutes = _num(df, "minutes_s1")
    matches = _num(df, "matches_s1")
    matches = matches.where(matches > 0)
    return minutes / matches


def _mean_injury_days_out(df):
    cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    slots = pd.DataFrame({c: _num(df, c) for c in cols}, index=df.index)
    return slots.mean(axis=1).astype(float)


def build_derived_features(df):
    specs = [
        ("def_duel_win_trend_slope",
         [f"Defensive duels won, %_s{k}" for k in range(1, 6)],
         _duel_win_trend_slope),
        ("def_duel_win_consistency",
         [f"Defensive duels won, %_s{k}" for k in range(1, 6)],
         _duel_win_consistency),
        ("successful_progressive_passes_p90_s1",
         ["Progressive passes per 90_s1", "Accurate progressive passes, %_s1"],
         _successful_progressive_passes_p90),
        ("aerial_wins_p90_s1",
         ["Aerial duels per 90_s1", "Aerial duels won, %_s1"],
         _aerial_wins_p90),
        ("read_vs_commit_ratio_s1",
         ["Interceptions per 90_s1", "Sliding tackles per 90_s1"],
         _read_vs_commit_ratio),
        ("foul_rate_per_defensive_duel_s1",
         ["Fouls per 90_s1", "Defensive duels per 90_s1"],
         _foul_rate_per_defensive_duel),
        ("league_tier_step_up_s1_s2",
         ["tier_s1", "tier_s2"],
         _league_tier_step_up),
        ("valuation_vs_career_peak_fee_s1",
         ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1"],
         _valuation_vs_career_peak_fee),
        ("minutes_per_appearance_s1",
         ["minutes_s1", "matches_s1"],
         _minutes_per_appearance),
        ("mean_injury_days_out_observed",
         [f"inj_days_out_s{k}" for k in range(1, 6)],
         _mean_injury_days_out),
        ("def_duel_win_deviation_from_career_s1",
         [f"Defensive duels won, %_s{k}" for k in range(1, 6)],
         _duel_win_deviation),
    ]

    out = {}
    for name, required, func in specs:
        if _missing_cols(df, required):
            out[name] = _nan_series(df)
        else:
            out[name] = func(df).reindex(df.index).astype(float)
            out[name].name = name

    result = pd.DataFrame(out, index=df.index)
    return result