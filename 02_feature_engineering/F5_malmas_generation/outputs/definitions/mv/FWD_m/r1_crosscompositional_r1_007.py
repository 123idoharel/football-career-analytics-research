def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_div(numer, denom):
    denom_clean = denom.where(denom != 0)
    return numer / denom_clean


def _missing_inputs(df, cols):
    return [c for c in cols if c not in df.columns]


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. market_price_per_xg_s1
    base = ["mv_season_end_eur_s1", "xG per 90_s1"]
    if _missing_inputs(df, base):
        out["market_price_per_xg_s1"] = np.nan
    else:
        mv = _numeric_column(df, "mv_season_end_eur_s1").where(lambda s: s > 0)
        xg = _numeric_column(df, "xG per 90_s1").where(lambda s: s > 0)
        out["market_price_per_xg_s1"] = _safe_div(np.log(mv), xg)

    # 2. league_adjusted_xg_per90_s1
    base = ["xG per 90_s1", "tier_s1"]
    if _missing_inputs(df, base):
        out["league_adjusted_xg_per90_s1"] = np.nan
    else:
        xg = _numeric_column(df, "xG per 90_s1")
        tier = _numeric_column(df, "tier_s1")
        out["league_adjusted_xg_per90_s1"] = xg * (9 - tier) / 8

    # 3. successful_progressive_passes_per90_s1
    base = ["Progressive passes per 90_s1", "Accurate progressive passes, %_s1"]
    if _missing_inputs(df, base):
        out["successful_progressive_passes_per90_s1"] = np.nan
    else:
        pp = _numeric_column(df, "Progressive passes per 90_s1")
        acc = _numeric_column(df, "Accurate progressive passes, %_s1")
        out["successful_progressive_passes_per90_s1"] = pp * acc / 100

    # 4. xg_per_box_touch_s1
    base = ["xG per 90_s1", "Touches in box per 90_s1"]
    if _missing_inputs(df, base):
        out["xg_per_box_touch_s1"] = np.nan
    else:
        xg = _numeric_column(df, "xG per 90_s1")
        touches = _numeric_column(df, "Touches in box per 90_s1")
        out["xg_per_box_touch_s1"] = _safe_div(xg, touches)

    # 5. head_goals_per_aerial_win_s1
    base = ["Head goals per 90_s1", "Aerial duels per 90_s1", "Aerial duels won, %_s1"]
    if _missing_inputs(df, base):
        out["head_goals_per_aerial_win_s1"] = np.nan
    else:
        head = _numeric_column(df, "Head goals per 90_s1")
        aerial = _numeric_column(df, "Aerial duels per 90_s1")
        won_pct = _numeric_column(df, "Aerial duels won, %_s1")
        aerial_wins = aerial * won_pct / 100
        out["head_goals_per_aerial_win_s1"] = _safe_div(head, aerial_wins)

    # 6. goal_output_change_per_tier_step
    base = ["Goals per 90_s1", "Goals per 90_s2", "tier_s1", "tier_s2"]
    if _missing_inputs(df, base):
        out["goal_output_change_per_tier_step"] = np.nan
    else:
        g1 = _numeric_column(df, "Goals per 90_s1")
        g2 = _numeric_column(df, "Goals per 90_s2")
        t1 = _numeric_column(df, "tier_s1")
        t2 = _numeric_column(df, "tier_s2")
        out["goal_output_change_per_tier_step"] = (g1 - g2) * (t2 - t1)

    # 7. shots_on_target_per90_s1
    base = ["Shots per 90_s1", "Shots on target, %_s1"]
    if _missing_inputs(df, base):
        out["shots_on_target_per90_s1"] = np.nan
    else:
        shots = _numeric_column(df, "Shots per 90_s1")
        sot = _numeric_column(df, "Shots on target, %_s1")
        out["shots_on_target_per90_s1"] = shots * sot / 100

    # 8. xa_per_key_pass_s1
    base = ["xA per 90_s1", "Key passes per 90_s1"]
    if _missing_inputs(df, base):
        out["xa_per_key_pass_s1"] = np.nan
    else:
        xa = _numeric_column(df, "xA per 90_s1")
        kp = _numeric_column(df, "Key passes per 90_s1")
        out["xa_per_key_pass_s1"] = _safe_div(xa, kp)

    # 9. won_offensive_duels_per90_s1
    base = ["Offensive duels per 90_s1", "Offensive duels won, %_s1"]
    if _missing_inputs(df, base):
        out["won_offensive_duels_per90_s1"] = np.nan
    else:
        od = _numeric_column(df, "Offensive duels per 90_s1")
        odw = _numeric_column(df, "Offensive duels won, %_s1")
        out["won_offensive_duels_per90_s1"] = od * odw / 100

    # 10. dribble_to_shot_pipeline_s1
    base = ["Successful dribbles, %_s1", "Shot assists per 90_s1", "Dribbles per 90_s1"]
    if _missing_inputs(df, base):
        out["dribble_to_shot_pipeline_s1"] = np.nan
    else:
        succ = _numeric_column(df, "Successful dribbles, %_s1")
        sa = _numeric_column(df, "Shot assists per 90_s1")
        drib = _numeric_column(df, "Dribbles per 90_s1")
        out["dribble_to_shot_pipeline_s1"] = drib * succ / 100 * sa

    return out