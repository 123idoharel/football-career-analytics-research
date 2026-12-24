def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    denom = denominator.replace(0, np.nan)
    return numerator / denom


def _trend_normalised_vertical_accuracy(df):
    base = "Accurate vertical passes, %_s{}"
    slots = {}
    for k in range(1, 6):
        s = _get_numeric(df, base.format(k))
        slots[k] = s if s is not None else _nan_series(df)

    if all(slots[k].isna().all() for k in slots):
        return _nan_series(df)

    n = pd.Series(0.0, index=df.index)
    sum_t = pd.Series(0.0, index=df.index)
    sum_tt = pd.Series(0.0, index=df.index)
    sum_y = pd.Series(0.0, index=df.index)
    sum_ty = pd.Series(0.0, index=df.index)

    for k in range(1, 6):
        y = slots[k]
        observed = y.notna().astype(float)
        yf = y.fillna(0.0)
        t = -float(k)
        n += observed
        sum_t += t * observed
        sum_tt += (t * t) * observed
        sum_y += yf
        sum_ty += t * yf

    denom = n * sum_tt - sum_t ** 2
    numer = n * sum_ty - sum_t * sum_y
    slope = _safe_divide(numer, denom)
    mean_y = _safe_divide(sum_y, n)
    result = _safe_divide(slope, mean_y)
    result = result.where(n >= 2)
    return result.astype("float64")


def _mean_observed_vertical_accuracy(df):
    base = "Accurate vertical passes, %_s{}"
    cols = []
    for k in range(1, 6):
        s = _get_numeric(df, base.format(k))
        if s is not None:
            cols.append(s.rename(k))
    if not cols:
        return _nan_series(df)
    mat = pd.concat(cols, axis=1)
    return mat.mean(axis=1, skipna=True).astype("float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. vertical_accuracy_x_destination_club_strength
    vert_acc_s1 = _get_numeric(df, "Accurate vertical passes, %_s1")
    club_tier_d = _get_numeric(df, "club_tier_d")
    if vert_acc_s1 is not None and club_tier_d is not None:
        out["vertical_accuracy_x_destination_club_strength"] = (
            vert_acc_s1 / 100.0 * (5.0 - club_tier_d) / 4.0
        )
    else:
        out["vertical_accuracy_x_destination_club_strength"] = _nan_series(df)

    # 2. completed_vertical_passes_per_90_s1
    vert_per90_s1 = _get_numeric(df, "Vertical passes per 90_s1")
    if vert_per90_s1 is not None and vert_acc_s1 is not None:
        out["completed_vertical_passes_per_90_s1"] = (
            vert_per90_s1 * vert_acc_s1 / 100.0
        )
    else:
        out["completed_vertical_passes_per_90_s1"] = _nan_series(df)

    # 3. vertical_accuracy_trend_normalised
    out["vertical_accuracy_trend_normalised"] = _trend_normalised_vertical_accuracy(df)

    # 4. tier_step_x_passing_security_s1
    tier_s1 = _get_numeric(df, "tier_s1")
    tier_d = _get_numeric(df, "tier_d")
    acc_pass_s1 = _get_numeric(df, "Accurate passes, %_s1")
    if tier_s1 is not None and tier_d is not None and acc_pass_s1 is not None:
        out["tier_step_x_passing_security_s1"] = (
            (tier_s1 - tier_d) * acc_pass_s1 / 100.0
        )
    else:
        out["tier_step_x_passing_security_s1"] = _nan_series(df)

    # 5. vertical_accuracy_mean_observed
    out["vertical_accuracy_mean_observed"] = _mean_observed_vertical_accuracy(df)

    # 6. attacking_share_of_successful_actions_s1
    att_s1 = _get_numeric(df, "Successful attacking actions per 90_s1")
    def_s1 = _get_numeric(df, "Successful defensive actions per 90_s1")
    if att_s1 is not None and def_s1 is not None:
        total = att_s1 + def_s1
        out["attacking_share_of_successful_actions_s1"] = _safe_divide(att_s1, total)
    else:
        out["attacking_share_of_successful_actions_s1"] = _nan_series(df)

    # 7. completed_penalty_area_passes_per_90_s1
    pen_per90_s1 = _get_numeric(df, "Passes to penalty area per 90_s1")
    pen_acc_s1 = _get_numeric(df, "Accurate passes to penalty area, %_s1")
    if pen_per90_s1 is not None and pen_acc_s1 is not None:
        out["completed_penalty_area_passes_per_90_s1"] = (
            pen_per90_s1 * pen_acc_s1 / 100.0
        )
    else:
        out["completed_penalty_area_passes_per_90_s1"] = _nan_series(df)

    # 8. deep_completion_share_of_crosses_s1
    deep_cross_s1 = _get_numeric(df, "Deep completed crosses per 90_s1")
    cross_s1 = _get_numeric(df, "Crosses per 90_s1")
    if deep_cross_s1 is not None and cross_s1 is not None:
        out["deep_completion_share_of_crosses_s1"] = _safe_divide(deep_cross_s1, cross_s1)
    else:
        out["deep_completion_share_of_crosses_s1"] = _nan_series(df)

    # 9. log_market_value_x_passing_security_s1
    mv = _get_numeric(df, "mv_pre_transfer_eur")
    if mv is not None and acc_pass_s1 is not None:
        mv_valid = mv.where(mv >= 0)
        out["log_market_value_x_passing_security_s1"] = (
            np.log1p(mv_valid) * acc_pass_s1 / 100.0
        )
    else:
        out["log_market_value_x_passing_security_s1"] = _nan_series(df)

    return out