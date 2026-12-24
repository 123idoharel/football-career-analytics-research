def _norm(name):
    return str(name).strip().lower()


def _resolve_column(df, name):
    if name in df.columns:
        return name
    target = _norm(name)
    for c in df.columns:
        if isinstance(c, str) and _norm(c) == target:
            return c
    return None


def _numeric_series(df, name):
    col = _resolve_column(df, name)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _season_map(df, base):
    prefix = _norm(base) + "_s"
    mapping = {}
    for c in df.columns:
        if not isinstance(c, str):
            continue
        n = _norm(c)
        if n.startswith(prefix):
            tail = n[len(prefix):]
            if tail.isdigit():
                mapping[int(tail)] = c
    return mapping


def _mean_ratio_over_seasons(df, num_base, den_base):
    num_map = _season_map(df, num_base)
    den_map = _season_map(df, den_base)
    shared = sorted(set(num_map) & set(den_map))
    if not shared:
        return pd.Series(np.nan, index=df.index, dtype="float64")

    total = pd.Series(0.0, index=df.index, dtype="float64")
    count = pd.Series(0, index=df.index, dtype="int64")

    for k in shared:
        num = pd.to_numeric(df[num_map[k]], errors="coerce").astype("float64")
        den = pd.to_numeric(df[den_map[k]], errors="coerce").astype("float64")
        valid = num.notna() & den.notna() & (den > 0)
        ratio = (num / den.where(valid)).where(valid)
        total = total + ratio.fillna(0.0)
        count = count + valid.astype("int64")

    mean = total / count.where(count > 0)
    return mean.where(count > 0)


def _product_mean_over_seasons(df, a_base, b_base, divisor=100.0):
    a_map = _season_map(df, a_base)
    b_map = _season_map(df, b_base)
    shared = sorted(set(a_map) & set(b_map))
    if not shared:
        return pd.Series(np.nan, index=df.index, dtype="float64")

    total = pd.Series(0.0, index=df.index, dtype="float64")
    count = pd.Series(0, index=df.index, dtype="int64")

    for k in shared:
        a = pd.to_numeric(df[a_map[k]], errors="coerce").astype("float64")
        b = pd.to_numeric(df[b_map[k]], errors="coerce").astype("float64")
        valid = a.notna() & b.notna()
        prod = ((b * a) / divisor).where(valid)
        total = total + prod.fillna(0.0)
        count = count + valid.astype("int64")

    mean = total / count.where(count > 0)
    return mean.where(count > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # age_distance_from_peak_s1
    age = _numeric_series(df, "age_s1")
    out["age_distance_from_peak_s1"] = (age - 27).abs()

    # log_market_value_per_minute_s1
    mv = _numeric_series(df, "mv_season_end_eur_s1")
    minutes = _numeric_series(df, "minutes_s1")
    valid_lmv = mv.notna() & minutes.notna() & (mv > 0) & (minutes > 0)
    ratio_lmv = (mv / minutes.where(valid_lmv)).where(valid_lmv)
    out["log_market_value_per_minute_s1"] = np.log(ratio_lmv.where(ratio_lmv > 0))

    # progressive_pass_share_mean
    out["progressive_pass_share_mean"] = _mean_ratio_over_seasons(
        df, "Progressive passes per 90", "Passes per 90"
    )

    # long_ball_share_mean
    out["long_ball_share_mean"] = _mean_ratio_over_seasons(
        df, "Long passes per 90", "Passes per 90"
    )

    # successful_carry_volume_mean
    out["successful_carry_volume_mean"] = _product_mean_over_seasons(
        df, "Successful dribbles, %", "Dribbles per 90", divisor=100.0
    )

    # shot_block_share_of_defensive_work_s1
    blocks = _numeric_series(df, "Shots blocked per 90_s1")
    defensive = _numeric_series(df, "Successful defensive actions per 90_s1")
    valid_sb = blocks.notna() & defensive.notna() & (defensive > 0)
    out["shot_block_share_of_defensive_work_s1"] = (
        blocks / defensive.where(valid_sb)
    ).where(valid_sb)

    # goals_over_expected_ratio_s1
    goals = _numeric_series(df, "Goals per 90_s1")
    xg = _numeric_series(df, "xG per 90_s1")
    valid_g = goals.notna() & xg.notna() & (xg > 0)
    out["goals_over_expected_ratio_s1"] = (goals / xg.where(valid_g)).where(valid_g)

    return out