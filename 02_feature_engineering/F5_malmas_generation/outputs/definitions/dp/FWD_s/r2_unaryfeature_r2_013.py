def _safe_series(df, col):
    if col not in df.columns:
        raise KeyError(f"Missing required base column: {col}")
    return pd.to_numeric(df[col], errors="coerce")


def _check_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base columns: {missing}")


def derive_features(df):
    _check_columns(df, [
        "Passes to final third per 90",
        "Accurate passes to final third, %",
        "xA per 90",
        "Key passes per 90",
        "Shots per 90",
        "Touches in box per 90",
        "xG per 90",
        "pos_primary",
        "Long passes per 90",
        "Accurate long passes, %",
        "Crosses per 90",
        "Accurate crosses, %",
    ])

    out = pd.DataFrame(index=df.index)

    passes_ft = _safe_series(df, "Passes to final third per 90")
    acc_ft = _safe_series(df, "Accurate passes to final third, %")
    out["successful_final_third_passes_per_90"] = passes_ft * (acc_ft / 100)

    xa = _safe_series(df, "xA per 90")
    kp = _safe_series(df, "Key passes per 90")
    kp_valid = kp.where(kp > 0)
    out["xa_per_key_pass"] = xa / kp_valid

    shots = _safe_series(df, "Shots per 90")
    box_touches = _safe_series(df, "Touches in box per 90")
    bt_valid = box_touches.where(box_touches > 0)
    out["shot_to_box_touch_ratio"] = shots / bt_valid

    xg = _safe_series(df, "xG per 90")
    pos = df["pos_primary"]
    grp_mean = xg.groupby(pos).transform("mean")
    grp_std = xg.groupby(pos).transform("std")
    grp_std = grp_std.where(grp_std != 0)
    z = (xg - grp_mean) / grp_std
    z = z.where(xg.notna() & pos.notna())
    out["xg_per90_position_zscore"] = z

    long_p = _safe_series(df, "Long passes per 90")
    acc_long = _safe_series(df, "Accurate long passes, %")
    out["successful_long_passes_per_90"] = long_p * (acc_long / 100)

    crosses = _safe_series(df, "Crosses per 90")
    acc_cross = _safe_series(df, "Accurate crosses, %")
    out["successful_crosses_per_90"] = crosses * (acc_cross / 100)

    return out