SLOTS = ["s1", "s2", "s3", "s4", "s5"]


def _get_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base_name):
    return pd.DataFrame(
        {s: _get_col(df, f"{base_name}_{s}") for s in SLOTS},
        index=df.index,
    )


def _ball_winning_efficiency_mean(df):
    eff_cols = []
    for s in SLOTS:
        inter = _get_col(df, f"PAdj Interceptions_{s}")
        duels = _get_col(df, f"Defensive duels won, %_{s}")
        valid = inter.notna() & duels.notna()
        eff_cols.append((inter * duels / 100.0).where(valid))
    eff = pd.concat(eff_cols, axis=1)
    return eff.mean(axis=1, skipna=True)


def _progressive_pass_volume_log_change(df):
    p1 = _get_col(df, "Progressive passes per 90_s1")
    p2 = _get_col(df, "Progressive passes per 90_s2")
    p1 = p1.where(p1 > 0)
    p2 = p2.where(p2 > 0)
    return np.log(p1) - np.log(p2)


def _club_tier_move(df):
    t1 = _get_col(df, "club_tier_s1")
    t2 = _get_col(df, "club_tier_s2")
    return (t2 - t1).where(t1.notna() & t2.notna())


def _minutes_weighted_defensive_actions_per90(df):
    vals = _slot_frame(df, "Successful defensive actions per 90")
    mins = _slot_frame(df, "minutes")
    valid = vals.notna() & mins.notna() & (mins > 0)
    num = (vals * mins).where(valid).sum(axis=1, min_count=1)
    den = mins.where(valid).sum(axis=1, min_count=1)
    return num / den


def _peak_successful_defensive_actions_per90(df):
    vals = _slot_frame(df, "Successful defensive actions per 90")
    return vals.max(axis=1, skipna=True)


def _long_pass_accuracy_std(df):
    vals = _slot_frame(df, "Accurate long passes, %")
    count = vals.notna().sum(axis=1)
    std = vals.std(axis=1, ddof=0, skipna=True)
    return std.where(count >= 2)


def _aerial_duel_win_log_change(df):
    a1 = _get_col(df, "Aerial duels won, %_s1")
    a2 = _get_col(df, "Aerial duels won, %_s2")
    a1 = a1.where(a1 > 0)
    a2 = a2.where(a2 > 0)
    return np.log(a1) - np.log(a2)


def _fouls_per90_mean_observed(df):
    vals = _slot_frame(df, "Fouls per 90")
    return vals.mean(axis=1, skipna=True)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["ball_winning_efficiency_mean"] = _ball_winning_efficiency_mean(df)
    out["progressive_pass_volume_log_change_s1_vs_s2"] = _progressive_pass_volume_log_change(df)
    out["club_tier_move_s1_vs_s2"] = _club_tier_move(df)
    out["minutes_weighted_defensive_actions_per90"] = _minutes_weighted_defensive_actions_per90(df)
    out["peak_successful_defensive_actions_per90"] = _peak_successful_defensive_actions_per90(df)
    out["long_pass_accuracy_std"] = _long_pass_accuracy_std(df)
    out["aerial_duel_win_log_change_s1_vs_s2"] = _aerial_duel_win_log_change(df)
    out["fouls_per90_mean_observed"] = _fouls_per90_mean_observed(df)
    return out