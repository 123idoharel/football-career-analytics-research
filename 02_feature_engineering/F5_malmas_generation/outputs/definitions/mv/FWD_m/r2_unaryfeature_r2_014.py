def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _observed_slot_frame(df, base_pattern, slots=(1, 2, 3, 4, 5)):
    cols = {}
    for k in slots:
        col = base_pattern.format(k=k)
        cols[k] = _numeric_column(df, col)
    return pd.DataFrame(cols, index=df.index)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. log_valuation_vs_career_peak_fee_s1
    mv = _numeric_column(df, "mv_season_end_eur_s1")
    peak = _numeric_column(df, "tm_prior_max_fee_eur_s1")
    mv_pos = mv.where(mv > 0)
    peak_pos = peak.where(peak > 0)
    out["log_valuation_vs_career_peak_fee_s1"] = np.log(mv_pos) - np.log(peak_pos)

    # 2. penalty_taker_share_observed
    pen = _observed_slot_frame(df, "Penalties taken_s{k}")
    observed = pen.notna()
    n_observed = observed.sum(axis=1)
    n_taker = (pen > 0).where(observed).sum(axis=1, min_count=1)
    share = n_taker / n_observed.where(n_observed > 0)
    out["penalty_taker_share_observed"] = share.astype("float64")

    # 3. shots_on_target_per90_s1
    shots90 = _numeric_column(df, "Shots per 90_s1")
    sot_pct = _numeric_column(df, "Shots on target, %_s1")
    out["shots_on_target_per90_s1"] = shots90 * sot_pct / 100.0

    # 4. hold_up_target_share_s1
    long_recv = _numeric_column(df, "Received long passes per 90_s1")
    recv = _numeric_column(df, "Received passes per 90_s1")
    out["hold_up_target_share_s1"] = _safe_divide(long_recv, recv)

    # 5. aerial_duel_wins_per90_mean_observed
    duels = _observed_slot_frame(df, "Aerial duels per 90_s{k}")
    win_pct = _observed_slot_frame(df, "Aerial duels won, %_s{k}")
    wins_per90 = duels * win_pct / 100.0
    out["aerial_duel_wins_per90_mean_observed"] = wins_per90.mean(axis=1, skipna=True)

    # 6. defensive_duel_volume_mean_observed
    def_duels = _observed_slot_frame(df, "Defensive duels per 90_s{k}")
    out["defensive_duel_volume_mean_observed"] = def_duels.mean(axis=1, skipna=True)

    # 7. non_penalty_goal_share_s1
    np_goals = _numeric_column(df, "Non-penalty goals per 90_s1")
    goals = _numeric_column(df, "Goals per 90_s1")
    out["non_penalty_goal_share_s1"] = _safe_divide(np_goals, goals)

    # 8. assisted_shot_share_s1
    shot_assists = _numeric_column(df, "Shot assists per 90_s1")
    shots = _numeric_column(df, "Shots per 90_s1")
    out["assisted_shot_share_s1"] = _safe_divide(shot_assists, shots)

    return out