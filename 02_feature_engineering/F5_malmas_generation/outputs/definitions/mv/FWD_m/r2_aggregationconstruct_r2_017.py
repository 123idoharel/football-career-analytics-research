_SLOTS = [1, 2, 3, 4, 5]


def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _valuation_to_career_peak_fee_s1(df):
    mv = _num(df, "mv_season_end_eur_s1")
    tm = _num(df, "tm_prior_max_fee_eur_s1")
    denom = tm.where(tm > 0)
    return mv / denom


def _minutes_trend_vs_history(df):
    m1 = _num(df, "minutes_s1")
    prior = pd.concat([_num(df, f"minutes_s{k}") for k in _SLOTS[1:]], axis=1)
    prior_mean = prior.mean(axis=1, skipna=True)
    return m1 - prior_mean


def _shot_volume_minutes_weighted_history(df):
    num_parts = []
    den_parts = []
    for k in _SLOTS:
        shots = _num(df, f"Shots per 90_s{k}")
        mins = _num(df, f"minutes_s{k}")
        observed = shots.notna() & mins.notna()
        num_parts.append((shots * mins).where(observed))
        den_parts.append(mins.where(observed))
    num = pd.concat(num_parts, axis=1).sum(axis=1, min_count=1)
    den = pd.concat(den_parts, axis=1).sum(axis=1, min_count=1)
    den = den.where(den != 0)
    return num / den


def _progressive_carry_to_pass_ratio_s1(df):
    runs = _num(df, "Progressive runs per 90_s1")
    passes = _num(df, "Progressive passes per 90_s1")
    denom = passes.where(passes != 0)
    return runs / denom


def _box_involvement_mean_observed(df):
    means = []
    for k in _SLOTS:
        touches = _num(df, f"Touches in box per 90_s{k}")
        pen_passes = _num(df, f"Passes to penalty area per 90_s{k}")
        both = touches.notna() & pen_passes.notna()
        means.append(((touches + pen_passes) / 2.0).where(both))
    return pd.concat(means, axis=1).mean(axis=1, skipna=True)


def _goal_conversion_consistency_observed(df):
    vals = pd.concat(
        [_num(df, f"Goal conversion, %_s{k}") for k in _SLOTS], axis=1
    )
    std = vals.std(axis=1, ddof=1, skipna=True)
    mean = vals.mean(axis=1, skipna=True)
    mean = mean.where(mean != 0)
    return std / mean


def _offensive_duel_wins_per_90_s1(df):
    per90 = _num(df, "Offensive duels per 90_s1")
    pct = _num(df, "Offensive duels won, %_s1")
    return per90 * pct / 100.0


def _fouls_drawn_minus_committed_s1(df):
    suffered = _num(df, "Fouls suffered per 90_s1")
    committed = _num(df, "Fouls per 90_s1")
    return suffered - committed


def derive_features(df):
    out = {
        "valuation_to_career_peak_fee_s1": _valuation_to_career_peak_fee_s1(df),
        "minutes_trend_vs_history": _minutes_trend_vs_history(df),
        "shot_volume_minutes_weighted_history": _shot_volume_minutes_weighted_history(df),
        "progressive_carry_to_pass_ratio_s1": _progressive_carry_to_pass_ratio_s1(df),
        "box_involvement_mean_observed": _box_involvement_mean_observed(df),
        "goal_conversion_consistency_observed": _goal_conversion_consistency_observed(df),
        "offensive_duel_wins_per_90_s1": _offensive_duel_wins_per_90_s1(df),
        "fouls_drawn_minus_committed_s1": _fouls_drawn_minus_committed_s1(df),
    }
    return pd.DataFrame(out, index=df.index)