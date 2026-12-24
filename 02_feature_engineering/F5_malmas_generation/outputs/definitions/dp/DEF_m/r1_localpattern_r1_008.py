def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_slots(df, base, slots=(1, 2, 3, 4, 5)):
    return pd.DataFrame(
        {f"s{k}": _get_numeric(df, f"{base}_s{k}") for k in slots},
        index=df.index,
    )


def _safe_div(numer, denom):
    denom_clean = denom.where(denom != 0)
    result = numer / denom_clean
    return result.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    out = {}

    # 1. interception share of defensive output (s1)
    interceptions = _get_numeric(df, "Interceptions per 90_s1")
    succ_def = _get_numeric(df, "Successful defensive actions per 90_s1")
    out["interception_share_of_defensive_output_s1"] = _safe_div(interceptions, succ_def)

    # 2. long ball directness (s1)
    long_passes = _get_numeric(df, "Long passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    out["long_ball_directness_s1"] = _safe_div(long_passes, passes)

    # 3. defensive duel win step vs own history
    duel_slots = _get_slots(df, "Defensive duels won, %")
    older_duels = duel_slots[["s2", "s3", "s4", "s5"]]
    older_count = older_duels.notna().sum(axis=1)
    older_mean = older_duels.mean(axis=1)
    step = duel_slots["s1"] - older_mean
    step = step.where(duel_slots["s1"].notna() & (older_count >= 1))
    out["def_duel_win_step_vs_history"] = step.astype(float)

    # 4. completed passes per 90 (s1)
    acc_s1 = _get_numeric(df, "Accurate passes, %_s1")
    out["completed_passes_per90_s1"] = passes * acc_s1 / 100.0

    # 5. pass accuracy coefficient of variation across observed seasons
    acc_slots = _get_slots(df, "Accurate passes, %")
    acc_count = acc_slots.notna().sum(axis=1)
    acc_mean = acc_slots.mean(axis=1)
    acc_std = acc_slots.std(axis=1, ddof=0)
    cv = _safe_div(acc_std, acc_mean)
    cv = cv.where((acc_count >= 2) & (acc_mean != 0))
    out["pass_accuracy_cv_observed"] = cv.astype(float)

    # 6. shots blocked anomaly (s1 vs s2..s5)
    blk_slots = _get_slots(df, "Shots blocked per 90")
    blk_older = blk_slots[["s2", "s3", "s4", "s5"]]
    blk_count = blk_older.notna().sum(axis=1)
    blk_mean = blk_older.mean(axis=1)
    blk_std = blk_older.std(axis=1, ddof=0)
    anomaly = (blk_slots["s1"] - blk_mean) / blk_std.where(blk_std != 0)
    anomaly = anomaly.where(blk_slots["s1"].notna() & (blk_count >= 2))
    out["shots_blocked_anomaly_s1"] = anomaly.replace([np.inf, -np.inf], np.nan).astype(float)

    # 7. carry to pass progression mix (s1)
    prog_runs = _get_numeric(df, "Progressive runs per 90_s1")
    prog_passes = _get_numeric(df, "Progressive passes per 90_s1")
    out["carry_to_pass_progression_mix_s1"] = _safe_div(prog_runs, prog_passes)

    # 8. tackle share of defensive duels (s1)
    sliding = _get_numeric(df, "Sliding tackles per 90_s1")
    def_duels = _get_numeric(df, "Defensive duels per 90_s1")
    out["tackle_share_of_defensive_duels_s1"] = _safe_div(sliding, def_duels)

    # 9. offensive duels won per 90 (s1)
    off_duels = _get_numeric(df, "Offensive duels per 90_s1")
    off_pct = _get_numeric(df, "Offensive duels won, %_s1")
    out["offensive_duels_won_per90_s1"] = off_duels * off_pct / 100.0

    # 10. defensive duel peak ratio (s1 vs own best season)
    duel_max = duel_slots.max(axis=1)
    peak = _safe_div(duel_slots["s1"], duel_max)
    peak = peak.where(duel_max.notna() & (duel_max != 0))
    out["def_duel_won_peak_ratio_s1"] = peak.astype(float)

    return pd.DataFrame(out, index=df.index)