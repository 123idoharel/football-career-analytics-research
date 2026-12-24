def _slot_indices(df, base):
    prefix = f"{base}_s"
    found = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix) and c[len(prefix):].isdigit():
            found.append(int(c[len(prefix):]))
    return sorted(set(found))


def _per_slot_frame(df, num_base, den_base, op):
    ks = sorted(set(_slot_indices(df, num_base)) & set(_slot_indices(df, den_base)))
    if not ks:
        return None
    cols = []
    for k in ks:
        n = pd.to_numeric(df[f"{num_base}_s{k}"], errors="coerce")
        d = pd.to_numeric(df[f"{den_base}_s{k}"], errors="coerce")
        if op == "ratio":
            d = d.where(d != 0)
            v = n / d
        else:  # product of a rate and a percentage
            v = n * d / 100.0
        cols.append(v)
    return pd.concat(cols, axis=1)


def _observed_slot_mean(df, num_base, den_base, op):
    frame = _per_slot_frame(df, num_base, den_base, op)
    if frame is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return frame.mean(axis=1, skipna=True).astype("float64")


def _single_slot_ratio(df, num_base, den_base, slot=1):
    num_col, den_col = f"{num_base}_s{slot}", f"{den_base}_s{slot}"
    if num_col not in df.columns or den_col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    n = pd.to_numeric(df[num_col], errors="coerce")
    d = pd.to_numeric(df[den_col], errors="coerce").where(lambda x: x != 0)
    return (n / d).astype("float64")


def _goals_vs_tier_peer(df, slot=1):
    goals_col, tier_col = f"Goals per 90_s{slot}", f"tier_s{slot}"
    if goals_col not in df.columns or tier_col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    g = pd.to_numeric(df[goals_col], errors="coerce")
    t = df[tier_col]
    valid = g.notna() & t.notna()
    peer_mean = g[valid].groupby(t[valid]).mean()
    mapped = t.map(peer_mean).astype("float64")
    return (g - mapped).astype("float64")


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    out["xg_per_shot_observed_mean"] = _observed_slot_mean(
        df, "xG per 90", "Shots per 90", "ratio")

    out["box_touches_per_shot_observed_mean"] = _observed_slot_mean(
        df, "Touches in box per 90", "Shots per 90", "ratio")

    out["goals_per_90_vs_tier_peer_mean_s1"] = _goals_vs_tier_peer(df, slot=1)

    out["aerial_duels_won_per_90_observed_mean"] = _observed_slot_mean(
        df, "Aerial duels per 90", "Aerial duels won, %", "product")

    out["successful_dribbles_per_90_observed_mean"] = _observed_slot_mean(
        df, "Dribbles per 90", "Successful dribbles, %", "product")

    out["valuation_headroom_s1"] = _single_slot_ratio(
        df, "mv_end_eur", "tm_prior_max_fee_eur", slot=1)

    out["mean_injury_spell_length_observed"] = _observed_slot_mean(
        df, "inj_days_out", "inj_count", "ratio")

    out["shots_on_target_per_90_observed_mean"] = _observed_slot_mean(
        df, "Shots per 90", "Shots on target, %", "product")

    return out