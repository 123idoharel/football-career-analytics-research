def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _season_columns(df, base):
    prefix = base + "_s"
    cols = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix) and c[len(prefix):].isdigit():
            cols.append(c)
    return sorted(cols, key=lambda c: int(c[len(prefix):]))


def _mean_ratio_over_seasons(df, num_base, den_base, scale=1.0, require_den_positive=True):
    num_cols = _season_columns(df, num_base)
    den_cols = _season_columns(df, den_base)
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    if not num_cols or not den_cols:
        return result

    total = pd.Series(0.0, index=df.index, dtype="float64")
    count = pd.Series(0, index=df.index, dtype="int64")

    for num_c in num_cols:
        suffix = num_c[len(num_base):]
        den_c = den_base + suffix
        if den_c not in df.columns:
            continue
        num = pd.to_numeric(df[num_c], errors="coerce")
        den = pd.to_numeric(df[den_c], errors="coerce")
        valid = num.notna() & den.notna()
        if require_den_positive:
            valid = valid & (den > 0)
        ratio = (num * scale) / den.where(den != 0)
        total = total + ratio.where(valid, 0.0)
        count = count + valid.astype("int64")

    mean_vals = total / count.where(count > 0)
    return mean_vals


def _product_mean_over_seasons(df, a_base, b_base, divisor=100.0):
    a_cols = _season_columns(df, a_base)
    b_cols = _season_columns(df, b_base)
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    if not a_cols or not b_cols:
        return result

    total = pd.Series(0.0, index=df.index, dtype="float64")
    count = pd.Series(0, index=df.index, dtype="int64")

    for a_c in a_cols:
        suffix = a_c[len(a_base):]
        b_c = b_base + suffix
        if b_c not in df.columns:
            continue
        a = pd.to_numeric(df[a_c], errors="coerce")
        b = pd.to_numeric(df[b_c], errors="coerce")
        valid = a.notna() & b.notna()
        prod = b * a / divisor
        total = total + prod.where(valid, 0.0)
        count = count + valid.astype("int64")

    return total / count.where(count > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # age_distance_from_peak_s1
    age = _numeric_series(df, "age_s1")
    out["age_distance_from_peak_s1"] = (age - 27).abs()

    # log_market_value_per_minute_s1
    mv = _numeric_series(df, "mv_season_end_eur_s1")
    minutes = _numeric_series(df, "minutes_s1")
    valid_lmv = mv.notna() & minutes.notna() & (mv > 0) & (minutes > 0)
    safe_ratio = (mv / minutes.where(minutes > 0)).where(valid_lmv)
    out["log_market_value_per_minute_s1"] = np.log(safe_ratio.where(safe_ratio > 0))

    # progressive_pass_share_mean
    out["progressive_pass_share_mean"] = _mean_ratio_over_seasons(
        df, "Progressive passes per 90", "Passes per 90", scale=1.0, require_den_positive=True
    )

    # long_ball_share_mean
    out["long_ball_share_mean"] = _mean_ratio_over_seasons(
        df, "Long passes per 90", "Passes per 90", scale=1.0, require_den_positive=True
    )

    # successful_carry_volume_mean
    out["successful_carry_volume_mean"] = _product_mean_over_seasons(
        df, "Successful dribbles, %", "Dribbles per 90", divisor=100.0
    )

    # shot_block_share_of_defensive_work_s1
    blocks = _numeric_series(df, "Shots blocked per 90_s1")
    defensive = _numeric_series(df, "Successful defensive actions per 90_s1")
    valid_sb = blocks.notna() & defensive.notna() & (defensive != 0)
    out["shot_block_share_of_defensive_work_s1"] = (
        blocks / defensive.where(defensive != 0)
    ).where(valid_sb)

    # goals_over_expected_ratio_s1
    goals = _numeric_series(df, "Goals per 90_s1")
    xg = _numeric_series(df, "xG per 90_s1")
    valid_g = goals.notna() & xg.notna() & (xg > 0)
    out["goals_over_expected_ratio_s1"] = (goals / xg.where(xg > 0)).where(valid_g)

    return out