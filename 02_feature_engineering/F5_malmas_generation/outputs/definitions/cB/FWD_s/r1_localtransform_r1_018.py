def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numer, denom, require_positive_denom=True):
    valid = numer.notna() & denom.notna()
    if require_positive_denom:
        valid = valid & (denom > 0)
    else:
        valid = valid & (denom != 0)
    result = pd.Series(np.nan, index=numer.index, dtype="float64")
    result[valid] = numer[valid] / denom[valid]
    return result


def _pct_product(volume, pct):
    if volume is None or pct is None:
        return None
    return volume * pct / 100.0


def _all_nan(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def create_forward_role_features(df):
    idx = df.index
    out = {}

    xa = _safe_numeric(df, "xA per 90")
    xg = _safe_numeric(df, "xG per 90")
    if xa is not None and xg is not None:
        total = xg + xa
        out["creation_share_of_expected_output"] = _safe_ratio(xa, total)
    else:
        out["creation_share_of_expected_output"] = _all_nan(idx)

    # Requires 'tier' and 'Successful attacking actions per 90' (used in transform spec)
    sa = _safe_numeric(df, "Successful attacking actions per 90")
    if "tier" in df.columns and sa is not None:
        tier = df["tier"]
        ranked = sa.groupby(tier).transform(
            lambda s: s.rank(pct=True) if s.count() > 1 else pd.Series(np.nan, index=s.index)
        )
        out["successful_attacking_actions_pct_rank_within_tier"] = ranked.astype("float64")
    else:
        out["successful_attacking_actions_pct_rank_within_tier"] = _all_nan(idx)

    dribbles = _safe_numeric(df, "Dribbles per 90")
    dribbles_pct = _safe_numeric(df, "Successful dribbles, %")
    v = _pct_product(dribbles, dribbles_pct)
    out["successful_dribbles_per90"] = v if v is not None else _all_nan(idx)

    off_duels = _safe_numeric(df, "Offensive duels per 90")
    off_duels_pct = _safe_numeric(df, "Offensive duels won, %")
    v = _pct_product(off_duels, off_duels_pct)
    out["offensive_duels_won_per90"] = v if v is not None else _all_nan(idx)

    runs = _safe_numeric(df, "Progressive runs per 90")
    prog_passes = _safe_numeric(df, "Progressive passes per 90")
    if runs is not None and prog_passes is not None:
        out["progressive_carry_share"] = _safe_ratio(runs, runs + prog_passes)
    else:
        out["progressive_carry_share"] = _all_nan(idx)

    long_passes = _safe_numeric(df, "Long passes per 90")
    passes = _safe_numeric(df, "Passes per 90")
    if long_passes is not None and passes is not None:
        out["direct_play_share"] = _safe_ratio(long_passes, passes)
    else:
        out["direct_play_share"] = _all_nan(idx)

    box_passes = _safe_numeric(df, "Passes to penalty area per 90")
    box_acc_pct = _safe_numeric(df, "Accurate passes to penalty area, %")
    v = _pct_product(box_passes, box_acc_pct)
    out["completed_passes_to_box_per90"] = v if v is not None else _all_nan(idx)

    def_duels = _safe_numeric(df, "Defensive duels per 90")
    def_duels_pct = _safe_numeric(df, "Defensive duels won, %")
    v = _pct_product(def_duels, def_duels_pct)
    out["defensive_duels_won_per90"] = v if v is not None else _all_nan(idx)

    fouls_suffered = _safe_numeric(df, "Fouls suffered per 90")
    fouls = _safe_numeric(df, "Fouls per 90")
    if fouls_suffered is not None and fouls is not None:
        out["fouls_drawn_share"] = _safe_ratio(fouls_suffered, fouls_suffered + fouls)
    else:
        out["fouls_drawn_share"] = _all_nan(idx)

    return pd.DataFrame(out, index=idx)