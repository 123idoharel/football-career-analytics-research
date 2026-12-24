def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(num, den):
    den = den.where(den > 0)
    return num / den


def _group_z(values, groups):
    g = values.groupby(groups)
    mean = g.transform("mean")
    std = g.transform("std")
    count = g.transform("count")
    std = std.where(count > 1).replace(0, np.nan)
    return (values - mean) / std


def _tier_pct_rank(values, groups):
    return values.groupby(groups).rank(pct=True, na_option="keep")


def create_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Longest injury share of days out
    name = "longest_injury_share_of_days_out"
    if _has_columns(df, ["inj_max_days", "inj_days_out"]):
        out[name] = _safe_ratio(_num(df, "inj_max_days"), _num(df, "inj_days_out"))
    else:
        out[name] = _nan_series(df)

    # 2. Accuracy-weighted aerial yield
    name = "aerial_wins_per_90_yield"
    if _has_columns(df, ["Aerial duels per 90", "Aerial duels won, %"]):
        out[name] = _num(df, "Aerial duels per 90") * _num(df, "Aerial duels won, %") / 100
    else:
        out[name] = _nan_series(df)

    # 3. Interceptions percentile rank within tier
    name = "interceptions_pct_rank_within_tier"
    if _has_columns(df, ["tier", "Interceptions per 90"]):
        out[name] = _tier_pct_rank(_num(df, "Interceptions per 90"), df["tier"])
    else:
        out[name] = _nan_series(df)

    # 4. Long pass length z-score within club tier
    name = "long_pass_length_z_within_club_tier"
    if _has_columns(df, ["club_tier", "Average long pass length, m"]):
        out[name] = _group_z(_num(df, "Average long pass length, m"), df["club_tier"])
    else:
        out[name] = _nan_series(df)

    # 5. Sliding tackle share of defensive duels
    name = "sliding_tackle_share_of_defensive_duels"
    if _has_columns(df, ["Sliding tackles per 90", "Defensive duels per 90"]):
        out[name] = _safe_ratio(
            _num(df, "Sliding tackles per 90"), _num(df, "Defensive duels per 90")
        )
    else:
        out[name] = _nan_series(df)

    # 6. Fouls z-score within club tier
    name = "fouls_z_within_club_tier"
    if _has_columns(df, ["club_tier", "Fouls per 90"]):
        out[name] = _group_z(_num(df, "Fouls per 90"), df["club_tier"])
    else:
        out[name] = _nan_series(df)

    # 7. Progressive carry share
    name = "progressive_carry_share"
    if _has_columns(df, ["Progressive runs per 90", "Progressive passes per 90"]):
        runs = _num(df, "Progressive runs per 90")
        passes = _num(df, "Progressive passes per 90")
        out[name] = _safe_ratio(runs, runs + passes)
    else:
        out[name] = _nan_series(df)

    # 8. Box touches percentile rank within tier
    name = "box_touches_pct_rank_within_tier"
    if _has_columns(df, ["tier", "Touches in box per 90"]):
        out[name] = _tier_pct_rank(_num(df, "Touches in box per 90"), df["tier"])
    else:
        out[name] = _nan_series(df)

    # 9. Aerial share of all duels
    name = "aerial_share_of_all_duels"
    if _has_columns(df, ["Aerial duels per 90", "Duels per 90"]):
        out[name] = _safe_ratio(_num(df, "Aerial duels per 90"), _num(df, "Duels per 90"))
    else:
        out[name] = _nan_series(df)

    return out