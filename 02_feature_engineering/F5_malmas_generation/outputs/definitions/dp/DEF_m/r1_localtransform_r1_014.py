_DEF_COLS = [
    "Successful defensive actions per 90_s1",
    "Successful defensive actions per 90_s2",
    "Successful defensive actions per 90_s3",
    "Successful defensive actions per 90_s4",
    "Successful defensive actions per 90_s5",
]
_AERIAL_DUEL_COLS = [
    "Aerial duels per 90_s1",
    "Aerial duels per 90_s2",
    "Aerial duels per 90_s3",
    "Aerial duels per 90_s4",
    "Aerial duels per 90_s5",
]
_AERIAL_WON_COLS = [
    "Aerial duels won, %_s1",
    "Aerial duels won, %_s2",
    "Aerial duels won, %_s3",
    "Aerial duels won, %_s4",
    "Aerial duels won, %_s5",
]
_INT_COLS = [
    "PAdj Interceptions_s1",
    "PAdj Interceptions_s2",
    "PAdj Interceptions_s3",
    "PAdj Interceptions_s4",
    "PAdj Interceptions_s5",
]
_LONG_PASS_COLS = [
    "Average long pass length, m_s1",
    "Average long pass length, m_s2",
    "Average long pass length, m_s3",
    "Average long pass length, m_s4",
    "Average long pass length, m_s5",
]
_OFF_DUEL_COLS = [
    "Offensive duels won, %_s1",
    "Offensive duels won, %_s2",
    "Offensive duels won, %_s3",
    "Offensive duels won, %_s4",
    "Offensive duels won, %_s5",
]


def _numeric_or_nan(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _matrix(df, cols):
    return np.column_stack([_numeric_or_nan(df, c).values for c in cols]).astype(float)


def _slope_normalised(Y):
    m = Y.shape[1]
    t = -np.arange(1, m + 1, dtype=float)
    mask = ~np.isnan(Y)
    Yz = np.where(mask, Y, 0.0)
    n = mask.sum(axis=1).astype(float)
    St = (mask * t).sum(axis=1)
    Sy = Yz.sum(axis=1)
    Stt = (mask * t * t).sum(axis=1)
    Sty = (mask * t * Yz).sum(axis=1)
    denom = n * Stt - St ** 2
    ok_den = (n >= 2) & (denom != 0)
    den_safe = np.where(ok_den, denom, 1.0)
    slope = (n * Sty - St * Sy) / den_safe
    n_safe = np.where(n > 0, n, 1.0)
    mean = Sy / n_safe
    valid = ok_den & (mean != 0)
    mean_safe = np.where(valid, mean, 1.0)
    return np.where(valid, slope / mean_safe, np.nan)


def _observed_mean(Y):
    mask = ~np.isnan(Y)
    n = mask.sum(axis=1).astype(float)
    s = np.where(mask, Y, 0.0).sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    return np.where(n > 0, s / n_safe, np.nan)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. def_actions_trend_normalised
    Y_def = _matrix(df, _DEF_COLS)
    out["def_actions_trend_normalised"] = _slope_normalised(Y_def)

    # 2. aerial_win_rate_volume_weighted
    duels = _matrix(df, _AERIAL_DUEL_COLS)
    won = _matrix(df, _AERIAL_WON_COLS)
    both = ~np.isnan(duels) & ~np.isnan(won)
    d_b = np.where(both, duels, 0.0)
    w_b = np.where(both, won, 0.0)
    num = (w_b * d_b).sum(axis=1)
    den = d_b.sum(axis=1)
    valid = both.any(axis=1) & (den != 0)
    den_safe = np.where(valid, den, 1.0)
    out["aerial_win_rate_volume_weighted"] = np.where(valid, num / den_safe, np.nan)

    # 3. aerial_wins_per_90_s1
    d1 = _numeric_or_nan(df, "Aerial duels per 90_s1")
    w1 = _numeric_or_nan(df, "Aerial duels won, %_s1")
    out["aerial_wins_per_90_s1"] = (d1 * w1 / 100.0).values

    # 4. tackle_share_of_defensive_actions_s1
    tack = _numeric_or_nan(df, "Sliding tackles per 90_s1")
    act = _numeric_or_nan(df, "Successful defensive actions per 90_s1")
    act_ok = act.notna() & (act != 0)
    share = np.where(act_ok, tack.values / np.where(act_ok, act, 1.0).values, np.nan)
    out["tackle_share_of_defensive_actions_s1"] = share

    # 5. interception_level_mean_observed
    Y_int = _matrix(df, _INT_COLS)
    out["interception_level_mean_observed"] = _observed_mean(Y_int)

    # 6. progressive_completed_volume_s1
    prog = _numeric_or_nan(df, "Progressive passes per 90_s1")
    prog_acc = _numeric_or_nan(df, "Accurate progressive passes, %_s1")
    out["progressive_completed_volume_s1"] = (prog * prog_acc / 100.0).values

    # 7. long_pass_length_trend_normalised
    Y_lp = _matrix(df, _LONG_PASS_COLS)
    out["long_pass_length_trend_normalised"] = _slope_normalised(Y_lp)

    # 8. offensive_duel_win_mean_observed
    Y_off = _matrix(df, _OFF_DUEL_COLS)
    out["offensive_duel_win_mean_observed"] = _observed_mean(Y_off)

    # 9. age_development_stage_s1
    a = _numeric_or_nan(df, "age_s1").values
    stage = np.where(
        np.isnan(a),
        None,
        np.where(a < 24, "pre_peak", np.where(a <= 29, "prime", "post_peak")),
    )
    out["age_development_stage_s1"] = pd.Series(stage, index=df.index, dtype=object)

    return out[[
        "def_actions_trend_normalised",
        "aerial_win_rate_volume_weighted",
        "aerial_wins_per_90_s1",
        "tackle_share_of_defensive_actions_s1",
        "interception_level_mean_observed",
        "progressive_completed_volume_s1",
        "long_pass_length_trend_normalised",
        "offensive_duel_win_mean_observed",
        "age_development_stage_s1",
    ]]