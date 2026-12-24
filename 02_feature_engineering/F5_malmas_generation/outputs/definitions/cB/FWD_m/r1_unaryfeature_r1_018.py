def _safe_num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_div(num, den):
    den = den.where(den != 0)
    return (num / den).replace([np.inf, -np.inf], np.nan)


def _mean_over_slots(df, prefix, slots=range(1, 6)):
    cols = [f"{prefix}_s{k}" for k in slots if f"{prefix}_s{k}" in df.columns]
    if not cols:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    block = pd.concat([_safe_num(df, c) for c in cols], axis=1)
    block.columns = cols
    return block.mean(axis=1, skipna=True)


def _max_over_slots(df, prefix, slots=range(1, 6)):
    cols = [f"{prefix}_s{k}" for k in slots if f"{prefix}_s{k}" in df.columns]
    if not cols:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    block = pd.concat([_safe_num(df, c) for c in cols], axis=1)
    block.columns = cols
    return block.max(axis=1, skipna=True)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["xa90_mean_observed"] = _mean_over_slots(df, "xA per 90")

    goals_s1 = _safe_num(df, "Goals per 90_s1")
    xg_s1 = _safe_num(df, "xG per 90_s1")
    out["finishing_surplus_per90_s1"] = goals_s1 - xg_s1

    shots_s1 = _safe_num(df, "Shots per 90_s1")
    out["shot_quality_xg_per_shot_s1"] = _safe_div(xg_s1, shots_s1)

    head_s1 = _safe_num(df, "Head goals per 90_s1")
    out["header_goal_share_s1"] = _safe_div(head_s1, goals_s1)

    touch_s1 = _safe_num(df, "Touches in box per 90_s1")
    touch_peak = _max_over_slots(df, "Touches in box per 90")
    out["box_touch_peak_ratio_s1"] = _safe_div(touch_s1, touch_peak)

    parts = []
    for k in range(1, 6):
        acc_col = f"Accurate passes to penalty area, %_s{k}"
        vol_col = f"Passes to penalty area per 90_s{k}"
        if acc_col in df.columns and vol_col in df.columns:
            parts.append(
                (_safe_num(df, acc_col) / 100.0) * _safe_num(df, vol_col)
            )
    if parts:
        comp = pd.concat(parts, axis=1)
        out["completed_box_passes_per90_mean_observed"] = comp.mean(axis=1, skipna=True)
    else:
        out["completed_box_passes_per90_mean_observed"] = np.nan

    out["aerial_win_rate_mean_observed"] = _mean_over_slots(df, "Aerial duels won, %")

    tier_s1 = _safe_num(df, "club_tier_s1")
    tier_s2 = _safe_num(df, "club_tier_s2")
    out["club_tier_step_s1_vs_s2"] = tier_s2 - tier_s1

    prog_s1 = _safe_num(df, "Progressive passes per 90_s1")
    prog_other = [f"Progressive passes per 90_s{k}" for k in range(2, 6)
                  if f"Progressive passes per 90_s{k}" in df.columns]
    if prog_other:
        prog_block = pd.concat([_safe_num(df, c) for c in prog_other], axis=1)
        prog_baseline = prog_block.mean(axis=1, skipna=True)
    else:
        prog_baseline = pd.Series(np.nan, index=df.index, dtype="float64")
    out["progressive_passes_per90_trend_delta"] = prog_s1 - prog_baseline

    return out