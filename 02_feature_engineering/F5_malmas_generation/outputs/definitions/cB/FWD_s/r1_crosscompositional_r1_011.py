def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    def has(*cols):
        return all(c in df.columns for c in cols)

    # 1. attacking_1v1_success_index
    if has("Successful dribbles, %", "Offensive duels won, %"):
        dribble = _numeric_series(df, "Successful dribbles, %")
        duels = _numeric_series(df, "Offensive duels won, %")
        out["attacking_1v1_success_index"] = (dribble / 100.0) * (duels / 100.0) * 100.0
    else:
        out["attacking_1v1_success_index"] = np.nan

    # 2. aerial_wins_per_90
    if has("Aerial duels per 90", "Aerial duels won, %"):
        aerial_vol = _numeric_series(df, "Aerial duels per 90")
        aerial_pct = _numeric_series(df, "Aerial duels won, %")
        out["aerial_wins_per_90"] = aerial_vol * (aerial_pct / 100.0)
    else:
        out["aerial_wins_per_90"] = np.nan

    # 3. completed_penalty_area_passes_per_90
    if has("Accurate passes to penalty area, %", "Passes to penalty area per 90"):
        acc_pct = _numeric_series(df, "Accurate passes to penalty area, %")
        pass_vol = _numeric_series(df, "Passes to penalty area per 90")
        out["completed_penalty_area_passes_per_90"] = pass_vol * (acc_pct / 100.0)
    else:
        out["completed_penalty_area_passes_per_90"] = np.nan

    # 4. shots_per_box_touch
    if has("Shots per 90", "Touches in box per 90"):
        shots = _numeric_series(df, "Shots per 90")
        touches = _numeric_series(df, "Touches in box per 90")
        out["shots_per_box_touch"] = _safe_ratio(shots, touches)
    else:
        out["shots_per_box_touch"] = np.nan

    # 5. goals_per_on_target_shot
    if has("Goal conversion, %", "Shots on target, %"):
        conv = _numeric_series(df, "Goal conversion, %")
        on_target = _numeric_series(df, "Shots on target, %")
        out["goals_per_on_target_shot"] = _safe_ratio(conv, on_target)
    else:
        out["goals_per_on_target_shot"] = np.nan

    # 6. progression_by_carry_share
    if has("Progressive runs per 90", "Progressive passes per 90"):
        runs = _numeric_series(df, "Progressive runs per 90")
        passes = _numeric_series(df, "Progressive passes per 90")
        out["progression_by_carry_share"] = _safe_ratio(runs, runs + passes)
    else:
        out["progression_by_carry_share"] = np.nan

    # 7. log_market_value_z_within_tier
    if has("mv_end_eur", "tier"):
        mv = _numeric_series(df, "mv_end_eur")
        tier = df["tier"]
        log_mv = pd.Series(np.nan, index=df.index, dtype=float)
        positive = mv > 0
        log_mv[positive] = np.log(mv[positive])
        grouped = log_mv.groupby(tier)
        group_mean = grouped.transform("mean")
        group_std = grouped.transform("std")
        group_std = group_std.where(group_std > 0)
        out["log_market_value_z_within_tier"] = (log_mv - group_mean) / group_std
    else:
        out["log_market_value_z_within_tier"] = np.nan

    # 8. offensive_duel_share_of_total
    if has("Duels per 90", "Offensive duels per 90"):
        total = _numeric_series(df, "Duels per 90")
        offensive = _numeric_series(df, "Offensive duels per 90")
        out["offensive_duel_share_of_total"] = _safe_ratio(offensive, total)
    else:
        out["offensive_duel_share_of_total"] = np.nan

    # 9. fouls_drawn_to_committed_ratio
    if has("Fouls suffered per 90", "Fouls per 90"):
        drawn = _numeric_series(df, "Fouls suffered per 90")
        committed = _numeric_series(df, "Fouls per 90")
        out["fouls_drawn_to_committed_ratio"] = _safe_ratio(drawn, committed)
    else:
        out["fouls_drawn_to_committed_ratio"] = np.nan

    # 10. career_phase_by_competitive_context
    if has("age", "tier", "club_tier"):
        age = _numeric_series(df, "age")
        tier = df["tier"]
        club_tier = df["club_tier"]
        conditions = [age < 23, (age >= 23) & (age <= 28), age > 28]
        labels = ["pre_peak", "peak", "post_peak"]
        phase = pd.Series(np.select(conditions, labels, default=""), index=df.index)
        context = tier.astype(str) + "_" + club_tier.astype(str)
        value = phase + "|" + context
        valid = age.notna() & tier.notna() & club_tier.notna() & (phase != "")
        out["career_phase_by_competitive_context"] = value.where(valid, np.nan)
    else:
        out["career_phase_by_competitive_context"] = pd.Series(
            np.nan, index=df.index, dtype=object
        )

    return out