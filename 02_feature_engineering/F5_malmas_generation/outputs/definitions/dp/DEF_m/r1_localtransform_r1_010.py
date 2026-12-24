def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, template, slots=(1, 2, 3, 4, 5)):
    cols = [_numeric_series(df, template.format(k)).values for k in slots]
    return np.column_stack(cols).astype(float)


def _slope_normalised(Y):
    k = np.arange(1, Y.shape[1] + 1, dtype=float)
    t = -k
    mask = ~np.isnan(Y)
    n = mask.sum(axis=1).astype(float)
    Yz = np.where(mask, Y, 0.0)
    T = np.broadcast_to(t, Y.shape)
    St = (mask * T).sum(axis=1)
    Sy = Yz.sum(axis=1)
    Stt = (mask * T * T).sum(axis=1)
    Sty = (mask * T * Yz).sum(axis=1)
    denom = n * Stt - St ** 2
    valid_denom = (n >= 2) & (denom != 0)
    denom_safe = np.where(valid_denom, denom, 1.0)
    slope = (n * Sty - St * Sy) / denom_safe
    n_safe = np.where(n > 0, n, 1.0)
    mean = Sy / n_safe
    valid = valid_denom & (n > 0) & (mean != 0)
    mean_safe = np.where(valid, mean, 1.0)
    out = np.where(valid, slope / mean_safe, np.nan)
    return pd.Series(out)


def _observed_mean(Y):
    mask = ~np.isnan(Y)
    n = mask.sum(axis=1).astype(float)
    s = np.where(mask, Y, 0.0).sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    out = np.where(n > 0, s / n_safe, np.nan)
    return pd.Series(out)


def build_derived_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    # 1. def_actions_trend_normalised
    Y_def = _slot_matrix(df, "Successful defensive actions per 90_s{}")
    out["def_actions_trend_normalised"] = _slope_normalised(Y_def).values

    # 2. aerial_win_rate_volume_weighted
    duels = _slot_matrix(df, "Aerial duels per 90_s{}")
    won = _slot_matrix(df, "Aerial duels won, %_s{}")
    both = ~np.isnan(duels) & ~np.isnan(won)
    d_both = np.where(both, duels, 0.0)
    w_both = np.where(both, won, 0.0)
    num = (w_both * d_both).sum(axis=1)
    den = d_both.sum(axis=1)
    valid = both.any(axis=1) & (den != 0)
    den_safe = np.where(valid, den, 1.0)
    out["aerial_win_rate_volume_weighted"] = np.where(valid, num / den_safe, np.nan)

    # 3. aerial_wins_per_90_s1
    d1 = _numeric_series(df, "Aerial duels per 90_s1")
    w1 = _numeric_series(df, "Aerial duels won, %_s1")
    out["aerial_wins_per_90_s1"] = (d1 * w1 / 100.0).values

    # 4. tackle_share_of_defensive_actions_s1
    tack = _numeric_series(df, "Sliding tackles per 90_s1")
    act = _numeric_series(df, "Successful defensive actions per 90_s1")
    act_ok = act.notna() & (act != 0)
    out["tackle_share_of_defensive_actions_s1"] = np.where(
        act_ok, tack / act.where(act_ok, 1.0), np.nan
    )

    # 5. interception_level_mean_observed
    Y_int = _slot_matrix(df, "PAdj Interceptions_s{}")
    out["interception_level_mean_observed"] = _observed_mean(Y_int).values

    # 6. progressive_completed_volume_s1
    prog = _numeric_series(df, "Progressive passes per 90_s1")
    prog_acc = _numeric_series(df, "Accurate progressive passes, %_s1")
    out["progressive_completed_volume_s1"] = (prog * prog_acc / 100.0).values

    # 7. long_pass_length_trend_normalised
    Y_lp = _slot_matrix(df, "Average long pass length, m_s{}")
    out["long_pass_length_trend_normalised"] = _slope_normalised(Y_lp).values

    # 8. offensive_duel_win_mean_observed
    Y_off = _slot_matrix(df, "Offensive duels won, %_s{}")
    out["offensive_duel_win_mean_observed"] = _observed_mean(Y_off).values

    # 9. age_development_stage_s1
    age = _numeric_series(df, "age_s1")
    stage = pd.Series(None, index=index, dtype=object)
    stage[(age < 24)] = "pre_peak"
    stage[(age >= 24) & (age <= 29)] = "prime"
    stage[(age >= 30)] = "post_peak"
    stage[age.isna()] = None
    out["age_development_stage_s1"] = stage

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