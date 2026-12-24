def _numeric(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _safe_ratio(num, den):
    den = den.where(den > 0)
    return (num / den).replace([np.inf, -np.inf], np.nan)


def _all_present(*series):
    return all(s is not None for s in series)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    def nan_series():
        return pd.Series(np.nan, index=df.index, dtype="float64")

    # 1. xg_per_box_touch_s1
    xg = _numeric(df, "xG per 90_s1")
    touch_box = _numeric(df, "Touches in box per 90_s1")
    out["xg_per_box_touch_s1"] = (
        _safe_ratio(xg, touch_box) if _all_present(xg, touch_box) else nan_series()
    )

    # 2. deep_completion_penetration_rate_s1
    deep = _numeric(df, "Deep completions per 90_s1")
    passes = _numeric(df, "Passes per 90_s1")
    out["deep_completion_penetration_rate_s1"] = (
        _safe_ratio(deep, passes) if _all_present(deep, passes) else nan_series()
    )

    # 3. aerial_duels_won_per90_s1
    aerial = _numeric(df, "Aerial duels per 90_s1")
    aerial_pct = _numeric(df, "Aerial duels won, %_s1")
    out["aerial_duels_won_per90_s1"] = (
        (aerial * (aerial_pct / 100)).replace([np.inf, -np.inf], np.nan)
        if _all_present(aerial, aerial_pct)
        else nan_series()
    )

    # 4. injury_burden_log_mean_observed
    inj_slots = [_numeric(df, f"inj_days_out_s{k}") for k in range(1, 6)]
    inj_present = [s for s in inj_slots if s is not None]
    if inj_present:
        inj = pd.concat(inj_present, axis=1)
        inj = inj.where(inj > -1)  # log1p undefined for values <= -1
        logs = np.log1p(inj).replace([np.inf, -np.inf], np.nan)
        out["injury_burden_log_mean_observed"] = logs.mean(axis=1, skipna=True)
    else:
        out["injury_burden_log_mean_observed"] = nan_series()

    # 5. head_goal_share_s1
    goals = _numeric(df, "Goals per 90_s1")
    head_goals = _numeric(df, "Head goals per 90_s1")
    out["head_goal_share_s1"] = (
        _safe_ratio(head_goals, goals) if _all_present(goals, head_goals) else nan_series()
    )

    # 6. offensive_duels_won_per90_s1
    off_duels = _numeric(df, "Offensive duels per 90_s1")
    off_pct = _numeric(df, "Offensive duels won, %_s1")
    out["offensive_duels_won_per90_s1"] = (
        (off_duels * (off_pct / 100)).replace([np.inf, -np.inf], np.nan)
        if _all_present(off_duels, off_pct)
        else nan_series()
    )

    # 7. competition_adjusted_xg_per90_s1
    tier = _numeric(df, "tier_s1")
    out["competition_adjusted_xg_per90_s1"] = (
        (xg * (9 - tier)).replace([np.inf, -np.inf], np.nan)
        if _all_present(xg, tier)
        else nan_series()
    )

    # 8. progressive_carry_share_s1
    prog_runs = _numeric(df, "Progressive runs per 90_s1")
    prog_passes = _numeric(df, "Progressive passes per 90_s1")
    if _all_present(prog_runs, prog_passes):
        prog_total = prog_runs + prog_passes
        out["progressive_carry_share_s1"] = _safe_ratio(prog_runs, prog_total)
    else:
        out["progressive_carry_share_s1"] = nan_series()

    # 9. attacking_action_to_shot_ratio_s1
    actions = _numeric(df, "Successful attacking actions per 90_s1")
    shots = _numeric(df, "Shots per 90_s1")
    out["attacking_action_to_shot_ratio_s1"] = (
        _safe_ratio(actions, shots) if _all_present(actions, shots) else nan_series()
    )

    return out