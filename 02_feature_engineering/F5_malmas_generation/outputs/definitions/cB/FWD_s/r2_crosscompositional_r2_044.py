def _norm_name(s):
    return "".join(ch for ch in str(s).lower() if ch.isalnum())


def _resolve(df, name):
    if name in df.columns:
        return name
    target = _norm_name(name)
    for c in df.columns:
        if _norm_name(c) == target:
            return c
    return None


def _series(df, name):
    col = _resolve(df, name)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _product_pct(a, b):
    return a * b / 100.0


def _ratio_positive_den(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _log_ratio_positive(start, end):
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    ratio = (end / start).where(valid).astype(float)
    return np.log(ratio)


def _pair_product(df, a_name, b_name):
    a = _series(df, a_name)
    b = _series(df, b_name)
    if a is None or b is None:
        return _nan_series(df)
    return _product_pct(a, b)


def _tier_group_gap(df, value_name, group_name):
    v = _series(df, value_name)
    g_col = _resolve(df, group_name)
    if v is None or g_col is None:
        return _nan_series(df)
    tier_mean = v.groupby(df[g_col]).transform("mean")
    return v - tier_mean


def _rank_ladder(df, tier_name, club_name):
    t = _series(df, tier_name)
    c = _series(df, club_name)
    if t is None or c is None:
        return _nan_series(df)
    return (t - 1) * 4 + c


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["successful_crosses_per90"] = _pair_product(
        df, "Crosses per 90", "Accurate crosses, %"
    )

    out["successful_progressive_passes_per90"] = _pair_product(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )

    out["successful_dribbles_per90"] = _pair_product(
        df, "Dribbles per 90", "Successful dribbles, %"
    )

    out["defensive_duels_won_per90"] = _pair_product(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    start = _series(df, "mv_start_eur")
    end = _series(df, "mv_end_eur")
    if start is None or end is None:
        out["log_valuation_momentum"] = _nan_series(df)
    else:
        out["log_valuation_momentum"] = _log_ratio_positive(start, end)

    goals = _series(df, "Goals per 90")
    touches = _series(df, "Touches in box per 90")
    if goals is None or touches is None:
        out["goals_per_box_touch"] = _nan_series(df)
    else:
        out["goals_per_box_touch"] = _ratio_positive_den(goals, touches)

    out["shot_accuracy_gap_from_club_tier_mean"] = _tier_group_gap(
        df, "Shots on target, %", "club_tier"
    )

    out["competitive_environment_rank"] = _rank_ladder(df, "tier", "club_tier")

    return out