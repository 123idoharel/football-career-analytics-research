def _numeric_column(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _product(df, a_name, b_name):
    a = _numeric_column(df, a_name)
    b = _numeric_column(df, b_name)
    if a is None or b is None:
        return _nan_series(df)
    return a * b / 100.0


def _safe_ratio(df, num_name, den_name, strictly_positive_denominator=True):
    num = _numeric_column(df, num_name)
    den = _numeric_column(df, den_name)
    if num is None or den is None:
        return _nan_series(df)
    if strictly_positive_denominator:
        den = den.where(den > 0)
    return num / den


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Percentile rank of end-of-season market value within tier
    mv = _numeric_column(df, "mv_end_eur")
    if mv is not None and "tier" in df.columns:
        out["mv_end_pct_rank_within_tier"] = mv.groupby(df["tier"]).rank(
            pct=True, na_option="keep"
        )
    else:
        out["mv_end_pct_rank_within_tier"] = _nan_series(df)

    # 2. Defensive duels won per 90
    out["defensive_duels_won_per_90"] = _product(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )

    # 3. Completed passes into the box per 90
    out["completed_passes_to_box_per_90"] = _product(
        df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
    )

    # 4. Expected-assist quality per key pass
    out["chance_quality_per_key_pass"] = _safe_ratio(
        df, "xA per 90", "Key passes per 90"
    )

    # 5. Fouls drawn to fouls committed
    out["fouls_drawn_to_committed_ratio"] = _safe_ratio(
        df, "Fouls suffered per 90", "Fouls per 90"
    )

    # 6. Defensive duel workload z-score within club tier
    duels = _numeric_column(df, "Defensive duels per 90")
    if duels is not None and "club_tier" in df.columns:
        grp = duels.groupby(df["club_tier"])
        mean = grp.transform("mean")
        std = grp.transform("std")
        count = grp.transform("count")
        valid_std = std.where((count > 1) & (std > 0))
        out["defensive_duel_volume_z_within_club_tier"] = (duels - mean) / valid_std
    else:
        out["defensive_duel_volume_z_within_club_tier"] = _nan_series(df)

    # 7. Share of passes received relative to passes played
    out["pass_reception_share"] = _safe_ratio(
        df, "Received passes per 90", "Passes per 90"
    )

    # 8. Share of goals scored with the head
    out["head_goal_share_of_goals"] = _safe_ratio(
        df, "Head goals per 90", "Goals per 90"
    )

    # 9. End-of-season market value per 1000 minutes
    minutes = _numeric_column(df, "minutes")
    if mv is not None and minutes is not None:
        minutes_valid = minutes.where(minutes > 0)
        out["market_value_per_1000_minutes"] = mv * 1000.0 / minutes_valid
    else:
        out["market_value_per_1000_minutes"] = _nan_series(df)

    return out