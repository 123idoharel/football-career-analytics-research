MAX_SLOTS = 10
WEIGHT_PREFIX_DEFAULT = "matches"


def _get_slot(df, prefix, k):
    col = f"{prefix}_s{k}"
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return None


def _has_prefix(df, prefix):
    return any(f"{prefix}_s{k}" in df.columns for k in range(1, MAX_SLOTS + 1))


def _pooled_ratio(df, a_prefix, b_prefix, num_fn, den_fn, scale=1.0, weight_prefix=None):
    idx = df.index
    if not (_has_prefix(df, a_prefix) and _has_prefix(df, b_prefix)):
        return pd.Series(np.nan, index=idx, dtype=float)

    num = pd.Series(0.0, index=idx)
    den = pd.Series(0.0, index=idx)
    observed = pd.Series(False, index=idx)

    for k in range(1, MAX_SLOTS + 1):
        a = _get_slot(df, a_prefix, k)
        b = _get_slot(df, b_prefix, k)
        if a is None or b is None:
            continue

        mask = a.notna() & b.notna()
        w = None
        if weight_prefix is not None:
            w = _get_slot(df, weight_prefix, k)
            if w is not None:
                mask = mask & w.notna()
        if w is None:
            w = pd.Series(1.0, index=idx)

        num = num + num_fn(a, b, w).where(mask, 0.0)
        den = den + den_fn(a, b, w).where(mask, 0.0)
        observed = observed | mask

    den_safe = den.where(den != 0)
    result = (num / den_safe) * scale
    return result.where(observed & den.notna())


def _observed_mean(df, prefix):
    idx = df.index
    if not _has_prefix(df, prefix):
        return pd.Series(np.nan, index=idx, dtype=float)

    total = pd.Series(0.0, index=idx)
    count = pd.Series(0.0, index=idx)
    for k in range(1, MAX_SLOTS + 1):
        s = _get_slot(df, prefix, k)
        if s is None:
            continue
        m = s.notna()
        total = total + s.where(m, 0.0)
        count = count + m.astype(float)
    return (total / count.where(count > 0)).astype(float)


def _observed_sum(df, prefix):
    idx = df.index
    if not _has_prefix(df, prefix):
        return pd.Series(np.nan, index=idx, dtype=float)

    total = pd.Series(0.0, index=idx)
    count = pd.Series(0.0, index=idx)
    for k in range(1, MAX_SLOTS + 1):
        s = _get_slot(df, prefix, k)
        if s is None:
            continue
        m = s.notna()
        total = total + s.where(m, 0.0)
        count = count + m.astype(float)
    return total.where(count > 0).astype(float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    out["xa_per_key_pass_pooled"] = _pooled_ratio(
        df,
        a_prefix="xA per 90",
        b_prefix="Key passes per 90",
        num_fn=lambda a, b, w: a * w,
        den_fn=lambda a, b, w: b * w,
        scale=1.0,
        weight_prefix=WEIGHT_PREFIX_DEFAULT,
    )

    out["progressive_pass_share_pooled"] = _pooled_ratio(
        df,
        a_prefix="Progressive passes per 90",
        b_prefix="Passes per 90",
        num_fn=lambda a, b, w: a,
        den_fn=lambda a, b, w: b,
        scale=1.0,
    )

    out["dribble_success_volume_weighted"] = _pooled_ratio(
        df,
        a_prefix="Dribbles per 90",
        b_prefix="Successful dribbles, %",
        num_fn=lambda a, b, w: a * b / 100.0,
        den_fn=lambda a, b, w: a,
        scale=100.0,
    )

    out["club_tier_observed_mean"] = _observed_mean(df, "club_tier")

    out["tier_observed_mean"] = _observed_mean(df, "tier")

    out["acceleration_observed_mean"] = _observed_mean(df, "Accelerations per 90")

    out["aerial_duel_win_volume_weighted"] = _pooled_ratio(
        df,
        a_prefix="Aerial duels per 90",
        b_prefix="Aerial duels won, %",
        num_fn=lambda a, b, w: a * b / 100.0,
        den_fn=lambda a, b, w: a,
        scale=100.0,
    )

    out["defensive_duel_win_volume_weighted"] = _pooled_ratio(
        df,
        a_prefix="Defensive duels per 90",
        b_prefix="Defensive duels won, %",
        num_fn=lambda a, b, w: a * b / 100.0,
        den_fn=lambda a, b, w: a,
        scale=100.0,
    )

    out["minutes_observed_total"] = _observed_sum(df, "minutes")

    return out