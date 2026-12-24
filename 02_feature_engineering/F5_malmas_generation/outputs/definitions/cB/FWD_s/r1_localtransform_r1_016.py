def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_ratio(num, den):
    out = _nan_series(num.index)
    mask = num.notna() & den.notna() & (den > 0)
    out[mask] = num[mask] / den[mask]
    return out


def _product_pct(a, b):
    out = _nan_series(a.index)
    mask = a.notna() & b.notna()
    out[mask] = a[mask] * b[mask] / 100.0
    return out


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)

    # successful_dribbles_per90
    dribbles = _get_numeric(df, "Dribbles per 90")
    success_pct = _get_numeric(df, "Successful dribbles, %")
    if dribbles is None or success_pct is None:
        result["successful_dribbles_per90"] = _nan_series(df.index)
    else:
        result["successful_dribbles_per90"] = _product_pct(dribbles, success_pct)

    # long_pass_share_of_passes
    long_passes = _get_numeric(df, "Long passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    if long_passes is None or passes is None:
        result["long_pass_share_of_passes"] = _nan_series(df.index)
    else:
        result["long_pass_share_of_passes"] = _safe_ratio(long_passes, passes)

    # aerial_share_of_duels
    aerial = _get_numeric(df, "Aerial duels per 90")
    duels = _get_numeric(df, "Duels per 90")
    if aerial is None or duels is None:
        result["aerial_share_of_duels"] = _nan_series(df.index)
    else:
        result["aerial_share_of_duels"] = _safe_ratio(aerial, duels)

    # six_yard_box_cross_share
    box_crosses = _get_numeric(df, "Crosses to goalie box per 90")
    crosses = _get_numeric(df, "Crosses per 90")
    if box_crosses is None or crosses is None:
        result["six_yard_box_cross_share"] = _nan_series(df.index)
    else:
        result["six_yard_box_cross_share"] = _safe_ratio(box_crosses, crosses)

    # is_designated_penalty_taker
    penalties = _get_numeric(df, "Penalties taken")
    if penalties is None:
        result["is_designated_penalty_taker"] = _nan_series(df.index)
    else:
        flag = _nan_series(df.index)
        known = penalties.notna()
        flag[known] = (penalties[known] > 0).astype(float)
        result["is_designated_penalty_taker"] = flag

    # log_mv_end_eur
    mv = _get_numeric(df, "mv_end_eur")
    if mv is None:
        result["log_mv_end_eur"] = _nan_series(df.index)
    else:
        log_mv = _nan_series(df.index)
        mask = mv.notna() & (mv > 0)
        log_mv[mask] = np.log(mv[mask])
        result["log_mv_end_eur"] = log_mv

    # offensive_duel_win_z_within_tier
    off_duel = _get_numeric(df, "Offensive duels won, %")
    if off_duel is None or "tier" not in df.columns:
        result["offensive_duel_win_z_within_tier"] = _nan_series(df.index)
    else:
        tier = df["tier"]
        grp_mean = off_duel.groupby(tier).transform("mean")
        grp_std = off_duel.groupby(tier).transform("std")  # ddof=1; NaN for single member
        z = (off_duel - grp_mean) / grp_std
        z = z.replace([np.inf, -np.inf], np.nan)
        z = z.where(grp_std != 0)
        result["offensive_duel_win_z_within_tier"] = z.astype(float)

    # progressive_run_pct_rank_within_tier
    prog = _get_numeric(df, "Progressive runs per 90")
    if prog is None or "tier" not in df.columns:
        result["progressive_run_pct_rank_within_tier"] = _nan_series(df.index)
    else:
        tier = df["tier"]
        ranked = prog.groupby(tier).transform(lambda s: s.rank(pct=True))
        result["progressive_run_pct_rank_within_tier"] = ranked.astype(float)

    # fouls_drawn_per_dribble
    fouls = _get_numeric(df, "Fouls suffered per 90")
    dribbles_for_ratio = _get_numeric(df, "Dribbles per 90")
    if fouls is None or dribbles_for_ratio is None:
        result["fouls_drawn_per_dribble"] = _nan_series(df.index)
    else:
        result["fouls_drawn_per_dribble"] = _safe_ratio(fouls, dribbles_for_ratio)

    # is_tall_forward
    height = _get_numeric(df, "height")
    if height is None:
        result["is_tall_forward"] = _nan_series(df.index)
    else:
        flag = _nan_series(df.index)
        known = height.notna()
        flag[known] = (height[known] >= 185).astype(float)
        result["is_tall_forward"] = flag

    return result