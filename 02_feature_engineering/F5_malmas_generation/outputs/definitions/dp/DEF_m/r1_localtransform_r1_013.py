_SLOT_BASES = {
    "def": "Successful defensive actions per 90",
    "duels": "Aerial duels per 90",
    "won": "Aerial duels won, %",
    "tackles": "Sliding tackles per 90",
    "padj_int": "PAdj Interceptions",
    "prog": "Progressive passes per 90",
    "prog_acc": "Accurate progressive passes, %",
    "long_pass": "Average long pass length, m",
    "off_duel": "Offensive duels won, %",
    "age": "age",
}


def _build_slot_map(df):
    slot_map = {}
    for col in df.columns:
        if not isinstance(col, str) or "_s" not in col:
            continue
        base, _, suffix = col.rpartition("_s")
        if suffix.isdigit():
            slot_map.setdefault(base, {})[int(suffix)] = col
    return slot_map


def _get_series(df, slot_map, key, k=1):
    base = _SLOT_BASES[key]
    col = slot_map.get(base, {}).get(k)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, slot_map, key, slots=(1, 2, 3, 4, 5)):
    cols = [_get_series(df, slot_map, key, k).values for k in slots]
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
    return np.where(valid, slope / mean_safe, np.nan)


def _observed_mean(Y):
    mask = ~np.isnan(Y)
    n = mask.sum(axis=1).astype(float)
    s = np.where(mask, Y, 0.0).sum(axis=1)
    n_safe = np.where(n > 0, n, 1.0)
    return np.where(n > 0, s / n_safe, np.nan)


def build_derived_features(df):
    index = df.index
    out = pd.DataFrame(index=index)
    sm = _build_slot_map(df)

    # 1. def_actions_trend_normalised
    Y_def = _slot_matrix(df, sm, "def")
    out["def_actions_trend_normalised"] = _slope_normalised(Y_def)

    # 2. aerial_win_rate_volume_weighted
    duels = _slot_matrix(df, sm, "duels")
    won = _slot_matrix(df, sm, "won")
    both = ~np.isnan(duels) & ~np.isnan(won)
    d_both = np.where(both, duels, 0.0)
    w_both = np.where(both, won, 0.0)
    num = (w_both * d_both).sum(axis=1)
    den = d_both.sum(axis=1)
    valid = both.any(axis=1) & (den != 0)
    den_safe = np.where(valid, den, 1.0)
    out["aerial_win_rate_volume_weighted"] = np.where(valid, num / den_safe, np.nan)

    # 3. aerial_wins_per_90_s1
    d1 = _get_series(df, sm, "duels", 1)
    w1 = _get_series(df, sm, "won", 1)
    out["aerial_wins_per_90_s1"] = (d1 * w1 / 100.0).values

    # 4. tackle_share_of_defensive_actions_s1
    tack = _get_series(df, sm, "tackles", 1)
    act = _get_series(df, sm, "def", 1)
    act_ok = act.notna() & (act != 0)
    out["tackle_share_of_defensive_actions_s1"] = np.where(
        act_ok, tack / act.where(act_ok, 1.0), np.nan
    )

    # 5. interception_level_mean_observed
    Y_int = _slot_matrix(df, sm, "padj_int")
    out["interception_level_mean_observed"] = _observed_mean(Y_int)

    # 6. progressive_completed_volume_s1
    prog = _get_series(df, sm, "prog", 1)
    prog_acc = _get_series(df, sm, "prog_acc", 1)
    out["progressive_completed_volume_s1"] = (prog * prog_acc / 100.0).values

    # 7. long_pass_length_trend_normalised
    Y_lp = _slot_matrix(df, sm, "long_pass")
    out["long_pass_length_trend_normalised"] = _slope_normalised(Y_lp)

    # 8. offensive_duel_win_mean_observed
    Y_off = _slot_matrix(df, sm, "off_duel")
    out["offensive_duel_win_mean_observed"] = _observed_mean(Y_off)

    # 9. age_development_stage_s1
    age = _get_series(df, sm, "age", 1)
    a = age.values
    stage = np.where(
        np.isnan(a), None,
        np.where(a < 24, "pre_peak",
                 np.where(a <= 29, "prime", "post_peak"))
    )
    out["age_development_stage_s1"] = pd.Series(stage, index=index, dtype=object)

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