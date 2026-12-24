def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _all_nan(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _tail_indicator(series, threshold):
    out = pd.Series(np.nan, index=series.index, dtype="float64")
    valid = series.notna()
    out[valid] = (series[valid] > threshold).astype(float)
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. progression_volume_accuracy_quadrant
    prog_vol = _numeric_col(df, "Progressive passes per 90")
    prog_acc = _numeric_col(df, "Accurate progressive passes, %")
    if prog_vol is None or prog_acc is None:
        out["progression_volume_accuracy_quadrant"] = _all_nan(df)
    else:
        vol_med = prog_vol.quantile(0.5)
        acc_med = prog_acc.quantile(0.5)
        valid = prog_vol.notna() & prog_acc.notna()
        high_vol = prog_vol > vol_med
        high_acc = prog_acc > acc_med
        code = pd.Series(np.nan, index=df.index, dtype="float64")
        code[valid] = (
            (~high_vol[valid]).astype(float) * 0
            + (high_vol[valid]).astype(float) * 1
            + (high_acc[valid]).astype(float) * 2
        )
        code[valid] = (
            high_vol[valid].astype(float) + 2.0 * high_acc[valid].astype(float)
        )
        # Mapping: 0 = low vol/low acc, 1 = high vol/low acc,
        # 2 = low vol/high acc, 3 = high vol/high acc
        out["progression_volume_accuracy_quadrant"] = code

    # 2. smart_pass_elite_tail_flag
    smart = _numeric_col(df, "Smart passes per 90")
    if smart is None:
        out["smart_pass_elite_tail_flag"] = _all_nan(df)
        out["smart_pass_total_count"] = _all_nan(df)
    else:
        p95 = smart.quantile(0.95)
        out["smart_pass_elite_tail_flag"] = _tail_indicator(smart, p95)

        minutes = _numeric_col(df, "Minutes played")
        if minutes is None:
            out["smart_pass_total_count"] = _all_nan(df)
        else:
            out["smart_pass_total_count"] = smart * minutes / 90.0

    # 3. offensive_duel_share_of_all_duels
    off_duels = _numeric_col(df, "Offensive duels per 90")
    def_duels = _numeric_col(df, "Defensive duels per 90")
    if off_duels is None or def_duels is None:
        out["offensive_duel_share_of_all_duels"] = _all_nan(df)
    else:
        total = off_duels + def_duels
        out["offensive_duel_share_of_all_duels"] = _safe_divide(off_duels, total)

    # 4. flank_crossing_asymmetry
    left_cr = _numeric_col(df, "Crosses from left flank per 90")
    right_cr = _numeric_col(df, "Crosses from right flank per 90")
    if left_cr is None or right_cr is None:
        out["flank_crossing_asymmetry"] = _all_nan(df)
    else:
        total = left_cr + right_cr
        out["flank_crossing_asymmetry"] = _safe_divide(left_cr - right_cr, total)

    # 5. finishing_overperformance_vs_xg
    goals = _numeric_col(df, "Goals per 90")
    xg = _numeric_col(df, "xG per 90")
    if goals is None or xg is None:
        out["finishing_overperformance_vs_xg"] = _all_nan(df)
    else:
        out["finishing_overperformance_vs_xg"] = goals - xg

    # 6. creative_tail_breadth_count
    creative_cols = [
        "Key passes per 90",
        "xA per 90",
        "Shot assists per 90",
        "Passes to penalty area per 90",
    ]
    creative = {c: _numeric_col(df, c) for c in creative_cols}
    if any(v is None for v in creative.values()):
        out["creative_tail_breadth_count"] = _all_nan(df)
    else:
        any_null = pd.Series(False, index=df.index)
        count = pd.Series(0.0, index=df.index, dtype="float64")
        for c in creative_cols:
            s = creative[c]
            any_null = any_null | s.isna()
            count = count + (s > s.quantile(0.95)).astype(float)
        count = count.where(~any_null)
        out["creative_tail_breadth_count"] = count

    # 7. dribble_activity_presence_flag
    dribbles = _numeric_col(df, "Dribbles per 90")
    if dribbles is None:
        out["dribble_activity_presence_flag"] = _all_nan(df)
    else:
        flag = pd.Series(np.nan, index=df.index, dtype="float64")
        valid = dribbles.notna()
        flag[valid] = (dribbles[valid] > 0).astype(float)
        out["dribble_activity_presence_flag"] = flag

    return out