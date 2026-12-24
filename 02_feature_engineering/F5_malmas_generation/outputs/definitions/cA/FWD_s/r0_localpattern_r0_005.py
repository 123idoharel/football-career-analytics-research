def _numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(num, den):
    den_clean = den.where(den > 0)
    return num / den_clean


def _positive_indicator(values):
    out = pd.Series(np.nan, index=values.index, dtype="float64")
    out = out.mask(values > 0, 1.0)
    out = out.mask(values == 0, 0.0)
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    xg = _numeric_series(df, "xG per 90")
    shots = _numeric_series(df, "Shots per 90")
    if xg is None or shots is None:
        out["xg_per_shot_quality"] = np.nan
    else:
        out["xg_per_shot_quality"] = _safe_divide(xg, shots)

    np90 = _numeric_series(df, "Non-penalty goals per 90")
    goals90 = _numeric_series(df, "Goals per 90")
    if np90 is None or goals90 is None:
        out["open_play_goal_share"] = np.nan
    else:
        out["open_play_goal_share"] = _safe_divide(np90, goals90)

    if goals90 is None or xg is None:
        out["finishing_overperformance_p90"] = np.nan
    else:
        out["finishing_overperformance_p90"] = goals90 - xg

    minutes = _numeric_series(df, "minutes")
    matches = _numeric_series(df, "matches")
    if minutes is None or matches is None:
        out["available_minutes_share"] = np.nan
    else:
        possible = matches.where(matches > 0) * 90
        out["available_minutes_share"] = minutes / possible

    dribbles = _numeric_series(df, "Dribbles per 90")
    if dribbles is None:
        out["high_volume_dribbler_flag"] = np.nan
    else:
        threshold = dribbles.quantile(0.9)
        flag = (dribbles >= threshold).astype("float64")
        out["high_volume_dribbler_flag"] = flag.where(dribbles.notna())

    pens = _numeric_series(df, "Penalties taken")
    if pens is None:
        out["designated_penalty_taker"] = np.nan
    else:
        out["designated_penalty_taker"] = _positive_indicator(pens)

    head = _numeric_series(df, "Head goals per 90")
    if head is None:
        out["aerial_scorer_flag"] = np.nan
    else:
        out["aerial_scorer_flag"] = _positive_indicator(head)

    xa = _numeric_series(df, "xA per 90")
    key_passes = _numeric_series(df, "Key passes per 90")
    if xa is None or key_passes is None:
        out["xa_per_key_pass"] = np.nan
    else:
        out["xa_per_key_pass"] = _safe_divide(xa, key_passes)

    left = _numeric_series(df, "Crosses from left flank per 90")
    right = _numeric_series(df, "Crosses from right flank per 90")
    if left is None or right is None:
        out["flank_crossing_imbalance"] = np.nan
    else:
        total = left + right
        out["flank_crossing_imbalance"] = (left - right) / total.where(total > 0)

    return out