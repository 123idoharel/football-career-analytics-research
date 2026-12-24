def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_ratio(num, den):
    den_masked = den.where(den > 0)
    return num / den_masked


def _pct_product(base, pct):
    return base * pct / 100.0


def _compute_pre_assist_link_play_share(df):
    assists = _col(df, "Assists per 90")
    second = _col(df, "Second assists per 90")
    third = _col(df, "Third assists per 90")
    den = assists + second + third
    return _safe_ratio(second + third, den).rename("pre_assist_link_play_share")


def _compute_successful_progressive_passes_per90(df):
    prog = _col(df, "Progressive passes per 90")
    acc = _col(df, "Accurate progressive passes, %")
    return _pct_product(prog, acc).rename("successful_progressive_passes_per90")


def _compute_deep_completion_share_of_passes(df):
    deep = _col(df, "Deep completions per 90")
    passes = _col(df, "Passes per 90")
    return _safe_ratio(deep, passes).rename("deep_completion_share_of_passes")


def _compute_long_ball_receiving_share(df):
    long_rec = _col(df, "Received long passes per 90")
    rec = _col(df, "Received passes per 90")
    return _safe_ratio(long_rec, rec).rename("long_ball_receiving_share")


def _compute_successful_crosses_per90(df):
    crosses = _col(df, "Crosses per 90")
    acc = _col(df, "Accurate crosses, %")
    return _pct_product(crosses, acc).rename("successful_crosses_per90")


def _compute_offensive_duels_won_per90(df):
    duels = _col(df, "Offensive duels per 90")
    won = _col(df, "Offensive duels won, %")
    return _pct_product(duels, won).rename("offensive_duels_won_per90")


def _compute_defensive_duels_won_per90(df):
    duels = _col(df, "Defensive duels per 90")
    won = _col(df, "Defensive duels won, %")
    return _pct_product(duels, won).rename("defensive_duels_won_per90")


def _compute_valuation_vs_expected_contribution_gap(df):
    mv = _col(df, "mv_end_eur")
    xg = _col(df, "xG per 90")
    xa = _col(df, "xA per 90")
    contrib = xg + xa
    mv_pos = mv.where(mv > 0)
    contrib_pos = contrib.where(contrib > 0)
    gap = np.log(mv_pos) - np.log(contrib_pos)
    return pd.Series(gap, index=df.index, dtype=float).rename(
        "valuation_vs_expected_contribution_gap"
    )


def derive_features(df):
    parts = [
        _compute_pre_assist_link_play_share(df),
        _compute_successful_progressive_passes_per90(df),
        _compute_deep_completion_share_of_passes(df),
        _compute_long_ball_receiving_share(df),
        _compute_successful_crosses_per90(df),
        _compute_offensive_duels_won_per90(df),
        _compute_defensive_duels_won_per90(df),
        _compute_valuation_vs_expected_contribution_gap(df),
    ]
    result = pd.concat(parts, axis=1)
    result.index = df.index
    return result