def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numerator, denominator):
    # Denominators <= 0 (or NaN) become NaN, so the result is NaN without division warnings.
    safe_den = denominator.where(denominator > 0)
    return numerator / safe_den


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # open_play_goal_share
    npg = _get_numeric(df, "Non-penalty goals per 90")
    gp90 = _get_numeric(df, "Goals per 90")
    if npg is None or gp90 is None:
        out["open_play_goal_share"] = _nan_series(df.index)
    else:
        out["open_play_goal_share"] = _safe_ratio(npg, gp90)

    # successful_dribbles_per90
    dr90 = _get_numeric(df, "Dribbles per 90")
    dr_pct = _get_numeric(df, "Successful dribbles, %")
    if dr90 is None or dr_pct is None:
        out["successful_dribbles_per90"] = _nan_series(df.index)
    else:
        out["successful_dribbles_per90"] = dr90 * dr_pct / 100.0

    # aerial_duels_won_per90
    ad90 = _get_numeric(df, "Aerial duels per 90")
    ad_pct = _get_numeric(df, "Aerial duels won, %")
    if ad90 is None or ad_pct is None:
        out["aerial_duels_won_per90"] = _nan_series(df.index)
    else:
        out["aerial_duels_won_per90"] = ad90 * ad_pct / 100.0

    # assist_overperformance_per90
    ast90 = _get_numeric(df, "Assists per 90")
    xa90 = _get_numeric(df, "xA per 90")
    if ast90 is None or xa90 is None:
        out["assist_overperformance_per90"] = _nan_series(df.index)
    else:
        out["assist_overperformance_per90"] = ast90 - xa90

    # shots_per_box_touch
    shots90 = _get_numeric(df, "Shots per 90")
    box_touch90 = _get_numeric(df, "Touches in box per 90")
    if shots90 is None or box_touch90 is None:
        out["shots_per_box_touch"] = _nan_series(df.index)
    else:
        out["shots_per_box_touch"] = _safe_ratio(shots90, box_touch90)

    # penalty_taker_role
    pens = _get_numeric(df, "Penalties taken")
    if pens is None:
        out["penalty_taker_role"] = pd.Series(None, index=df.index, dtype=object)
    else:
        role = np.select(
            [pens == 0, pens <= 2, pens > 2],
            ["none", "occasional", "regular"],
            default="",
        )
        role = pd.Series(role, index=df.index, dtype=object)
        out["penalty_taker_role"] = role.where(pens.notna(), None)

    # carry_share_of_progression
    prun = _get_numeric(df, "Progressive runs per 90")
    ppass = _get_numeric(df, "Progressive passes per 90")
    if prun is None or ppass is None:
        out["carry_share_of_progression"] = _nan_series(df.index)
    else:
        out["carry_share_of_progression"] = _safe_ratio(prun, prun + ppass)

    # deep_cross_share
    deep_cross90 = _get_numeric(df, "Deep completed crosses per 90")
    cross90 = _get_numeric(df, "Crosses per 90")
    if deep_cross90 is None or cross90 is None:
        out["deep_cross_share"] = _nan_series(df.index)
    else:
        out["deep_cross_share"] = _safe_ratio(deep_cross90, cross90)

    # progressive_pass_pct_rank_within_tier
    if ppass is None or "tier" not in df.columns:
        out["progressive_pass_pct_rank_within_tier"] = _nan_series(df.index)
    else:
        tmp = pd.DataFrame({"tier": df["tier"], "ppass": ppass}, index=df.index)
        ranks = tmp.groupby("tier")["ppass"].rank(pct=True)
        out["progressive_pass_pct_rank_within_tier"] = ranks.where(ppass.notna())

    return out