def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _columns_present(df, cols):
    return all(col in df.columns for col in cols)


def _nan_feature(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _upper_tail_flag(series):
    threshold = series.quantile(0.95)
    if pd.isna(threshold):
        return pd.Series(np.nan, index=series.index, dtype="float64")
    flag = (series >= threshold).astype("float64")
    return flag.where(series.notna())


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # xg_per_shot_quality_s1
    base = ["xG per 90", "Shots per 90"]
    if _columns_present(df, base):
        xg = _numeric_column(df, "xG per 90")
        shots = _numeric_column(df, "Shots per 90")
        out["xg_per_shot_quality_s1"] = xg / shots.where(shots > 0)
    else:
        out["xg_per_shot_quality_s1"] = _nan_feature(df)

    # assist_minus_xa_per90_s1
    base = ["Assists per 90", "xA per 90"]
    if _columns_present(df, base):
        assists = _numeric_column(df, "Assists per 90")
        xa = _numeric_column(df, "xA per 90")
        out["assist_minus_xa_per90_s1"] = assists - xa
    else:
        out["assist_minus_xa_per90_s1"] = _nan_feature(df)

    # high_threat_tail_flag_s1
    if _columns_present(df, ["xG per 90"]):
        xg = _numeric_column(df, "xG per 90")
        out["high_threat_tail_flag_s1"] = _upper_tail_flag(xg)
    else:
        out["high_threat_tail_flag_s1"] = _nan_feature(df)

    # through_pass_sample_thin_flag_s1
    base = ["Through passes per 90", "Accurate through passes, %"]
    if _columns_present(df, base):
        tp = _numeric_column(df, "Through passes per 90")
        acc = _numeric_column(df, "Accurate through passes, %")
        mask = tp.notna() & acc.notna()
        flag = (tp < 0.3).astype("float64")
        out["through_pass_sample_thin_flag_s1"] = flag.where(mask)
    else:
        out["through_pass_sample_thin_flag_s1"] = _nan_feature(df)

    # offensive_duel_wins_per90_s1
    base = ["Offensive duels per 90", "Offensive duels won, %"]
    if _columns_present(df, base):
        duels = _numeric_column(df, "Offensive duels per 90")
        win_pct = _numeric_column(df, "Offensive duels won, %")
        out["offensive_duel_wins_per90_s1"] = duels * (win_pct / 100.0)
    else:
        out["offensive_duel_wins_per90_s1"] = _nan_feature(df)

    # carry_share_of_progression_s1
    base = ["Progressive runs per 90", "Progressive passes per 90"]
    if _columns_present(df, base):
        runs = _numeric_column(df, "Progressive runs per 90")
        passes = _numeric_column(df, "Progressive passes per 90")
        total = runs + passes
        out["carry_share_of_progression_s1"] = runs / total.where(total > 0)
    else:
        out["carry_share_of_progression_s1"] = _nan_feature(df)

    # six_yard_cross_share_s1
    base = ["Crosses to goalie box per 90", "Crosses per 90"]
    if _columns_present(df, base):
        box = _numeric_column(df, "Crosses to goalie box per 90")
        crosses = _numeric_column(df, "Crosses per 90")
        out["six_yard_cross_share_s1"] = box / crosses.where(crosses > 0)
    else:
        out["six_yard_cross_share_s1"] = _nan_feature(df)

    # injury_days_tail_flag_s1
    if _columns_present(df, ["inj_days_out"]):
        inj = _numeric_column(df, "inj_days_out")
        out["injury_days_tail_flag_s1"] = _upper_tail_flag(inj)
    else:
        out["injury_days_tail_flag_s1"] = _nan_feature(df)

    return out