def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_result(df, names):
    return pd.DataFrame({n: pd.Series(np.nan, index=df.index, dtype="float64") for n in names}, index=df.index)


def _safe_ratio(num, den):
    den_valid = den.where(den > 0)
    return num / den_valid


def _product_pct(a, b):
    return a * (b / 100.0)


def _log_diff(a, b):
    a_pos = a.where(a > 0)
    b_pos = b.where(b > 0)
    return np.log(a_pos) - np.log(b_pos)


def _height_zscore(df):
    height = _numeric_col(df, "height")
    height = height.where(height > 0)
    pos = df["pos_primary"]
    grp_mean = height.groupby(pos).transform("mean")
    grp_std = height.groupby(pos).transform("std")
    grp_std = grp_std.where(grp_std > 0)
    return (height - grp_mean) / grp_std


def derive_features(df):
    feature_names = [
        "progressive_passes_effective_s1",
        "xa_per_key_pass_s1",
        "penalty_area_passes_effective_s1",
        "shot_per_box_touch_s1",
        "crosses_effective_s1",
        "head_goal_share_s1",
        "market_value_log_momentum_s1",
        "height_position_zscore_s1",
    ]

    out = pd.DataFrame(index=df.index)

    # 1. progressive_passes_effective_s1
    a = _numeric_col(df, "Progressive passes per 90")
    b = _numeric_col(df, "Accurate progressive passes, %")
    if a is not None and b is not None:
        out["progressive_passes_effective_s1"] = _product_pct(a, b)
    else:
        out["progressive_passes_effective_s1"] = np.nan

    # 2. xa_per_key_pass_s1
    a = _numeric_col(df, "xA per 90")
    b = _numeric_col(df, "Key passes per 90")
    if a is not None and b is not None:
        out["xa_per_key_pass_s1"] = _safe_ratio(a, b)
    else:
        out["xa_per_key_pass_s1"] = np.nan

    # 3. penalty_area_passes_effective_s1
    a = _numeric_col(df, "Passes to penalty area per 90")
    b = _numeric_col(df, "Accurate passes to penalty area, %")
    if a is not None and b is not None:
        out["penalty_area_passes_effective_s1"] = _product_pct(a, b)
    else:
        out["penalty_area_passes_effective_s1"] = np.nan

    # 4. shot_per_box_touch_s1
    a = _numeric_col(df, "Shots per 90")
    b = _numeric_col(df, "Touches in box per 90")
    if a is not None and b is not None:
        out["shot_per_box_touch_s1"] = _safe_ratio(a, b)
    else:
        out["shot_per_box_touch_s1"] = np.nan

    # 5. crosses_effective_s1
    a = _numeric_col(df, "Crosses per 90")
    b = _numeric_col(df, "Accurate crosses, %")
    if a is not None and b is not None:
        out["crosses_effective_s1"] = _product_pct(a, b)
    else:
        out["crosses_effective_s1"] = np.nan

    # 6. head_goal_share_s1
    a = _numeric_col(df, "Head goals per 90")
    b = _numeric_col(df, "Goals per 90")
    if a is not None and b is not None:
        out["head_goal_share_s1"] = _safe_ratio(a, b)
    else:
        out["head_goal_share_s1"] = np.nan

    # 7. market_value_log_momentum_s1
    a = _numeric_col(df, "mv_pre_transfer_eur")
    b = _numeric_col(df, "mv_season_start_eur")
    if a is not None and b is not None:
        out["market_value_log_momentum_s1"] = _log_diff(a, b)
    else:
        out["market_value_log_momentum_s1"] = np.nan

    # 8. height_position_zscore_s1
    if "height" in df.columns and "pos_primary" in df.columns:
        out["height_position_zscore_s1"] = _height_zscore(df)
    else:
        out["height_position_zscore_s1"] = np.nan

    return out[feature_names].astype("float64")