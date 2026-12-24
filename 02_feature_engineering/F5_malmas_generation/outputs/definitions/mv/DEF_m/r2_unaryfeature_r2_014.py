_SLOTS = [1, 2, 3, 4, 5]


def _numeric_col(df, col_name):
    if col_name not in df.columns:
        return None
    return pd.to_numeric(df[col_name], errors="coerce")


def _slot_frame(df, stem):
    cols = {}
    for k in _SLOTS:
        s = _numeric_col(df, f"{stem}_s{k}")
        if s is not None:
            cols[f"s{k}"] = s
    if not cols:
        return None
    return pd.DataFrame(cols, index=df.index)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_mean(df, stem):
    frame = _slot_frame(df, stem)
    if frame is None:
        return _nan_series(df)
    return frame.mean(axis=1, skipna=True)


def _goal_contribution_slot_mean(df):
    goals = _slot_frame(df, "Goals per 90")
    assists = _slot_frame(df, "Assists per 90")
    if goals is None or assists is None:
        return _nan_series(df)
    common = [c for c in goals.columns if c in assists.columns]
    if not common:
        return _nan_series(df)
    g = goals[common]
    a = assists[common]
    both = g.notna() & a.notna()
    contrib = (g + a).where(both)
    return contrib.mean(axis=1, skipna=True)


def _log_gap(df):
    mv = _numeric_col(df, "mv_season_end_eur_s1")
    tm = _numeric_col(df, "tm_prior_max_fee_eur_s1")
    if mv is None or tm is None:
        return _nan_series(df)
    valid = (mv > 0) & (tm > 0)
    ratio = mv.where(valid) / tm.where(valid)
    return np.log(ratio)


def _recent_minus_mean(df, stem):
    s1 = _numeric_col(df, f"{stem}_s1")
    if s1 is None:
        return _nan_series(df)
    baseline = _slot_mean(df, stem)
    return (s1 - baseline).where(s1.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["mv_to_career_peak_fee_log_gap_s1"] = _log_gap(df)

    off_mean = _slot_mean(df, "Offensive duels won, %")
    def_mean = _slot_mean(df, "Defensive duels won, %")

    out["offensive_duel_win_mean_observed"] = off_mean
    out["offensive_duel_win_recent_minus_mean"] = _recent_minus_mean(
        df, "Offensive duels won, %"
    )

    out["goal_contribution_per90_mean_observed"] = _goal_contribution_slot_mean(df)

    out["progressive_runs_per90_mean_observed"] = _slot_mean(
        df, "Progressive runs per 90"
    )

    out["touches_in_box_per90_mean_observed"] = _slot_mean(
        df, "Touches in box per 90"
    )

    out["injury_spell_count_mean_observed"] = _slot_mean(df, "inj_count")

    out["fouls_suffered_per90_mean_observed"] = _slot_mean(
        df, "Fouls suffered per 90"
    )

    out["pass_security_mean_observed"] = _slot_mean(df, "Accurate passes, %")

    out["def_minus_off_duel_win_mean_observed"] = def_mean - off_mean

    return out