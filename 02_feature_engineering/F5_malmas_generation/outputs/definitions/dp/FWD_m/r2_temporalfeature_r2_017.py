def _numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_product_mean(df, pairs):
    total = pd.Series(0.0, index=df.index, dtype=float)
    count = pd.Series(0.0, index=df.index, dtype=float)
    for a, b in pairs:
        if a not in df.columns or b not in df.columns:
            continue
        x = _numeric(df, a)
        y = _numeric(df, b)
        valid = x.notna() & y.notna()
        prod = (x * y / 100.0).where(valid)
        total = total + prod.fillna(0.0)
        count = count + valid.astype(float)
    result = total / count.where(count > 0)
    return result.astype(float)


def _finisher_creator_balance_s1(df):
    xg = _numeric(df, "xG per 90_s1")
    xa = _numeric(df, "xA per 90_s1")
    denom = xg + xa
    valid = xg.notna() & xa.notna() & denom.notna() & (denom != 0)
    return ((xg - xa) / denom).where(valid).astype(float)


def _minutes_per_match_s1(df):
    minutes = _numeric(df, "minutes_s1")
    matches = _numeric(df, "matches_s1")
    valid = minutes.notna() & matches.notna() & (matches != 0)
    return (minutes / matches).where(valid).astype(float)


def _is_central_forward_s1(df):
    if "pos_primary_s1" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    pos = df["pos_primary_s1"]
    non_null = pos.notna()
    is_cf = pos.astype(str).str.strip().str.upper() == "CF"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out[non_null] = is_cf[non_null].astype(float)
    return out


def _recent_minutes_share_vs_history(df):
    obs = pd.concat([_numeric(df, f"minutes_s{k}") for k in range(1, 6)], axis=1)
    obs.columns = [f"minutes_s{k}" for k in range(1, 6)]
    m1 = obs["minutes_s1"]
    mean_all = obs.mean(axis=1)
    older_observed = obs[["minutes_s2", "minutes_s3", "minutes_s4", "minutes_s5"]].notna().sum(axis=1) > 0
    valid = m1.notna() & older_observed & mean_all.notna() & (mean_all != 0)
    return (m1 / mean_all).where(valid).astype(float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["finisher_creator_balance_s1"] = _finisher_creator_balance_s1(df)

    out["completed_progressive_passes_per90_mean"] = _slot_product_mean(
        df,
        [(f"Progressive passes per 90_s{k}", f"Accurate progressive passes, %_s{k}") for k in range(1, 6)],
    )

    out["minutes_per_match_s1"] = _minutes_per_match_s1(df)

    out["shots_on_target_per90_mean"] = _slot_product_mean(
        df,
        [(f"Shots per 90_s{k}", f"Shots on target, %_s{k}") for k in range(1, 6)],
    )

    out["defensive_duel_wins_per90_mean"] = _slot_product_mean(
        df,
        [(f"Defensive duels per 90_s{k}", f"Defensive duels won, %_s{k}") for k in range(1, 6)],
    )

    out["is_central_forward_s1"] = _is_central_forward_s1(df)

    out["recent_minutes_share_vs_history"] = _recent_minutes_share_vs_history(df)

    return out