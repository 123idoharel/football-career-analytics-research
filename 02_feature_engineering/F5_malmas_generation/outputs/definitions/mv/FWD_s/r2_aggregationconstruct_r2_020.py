def _get_series(df, col_name, index):
    if col_name not in df.columns:
        return None
    return pd.to_numeric(df[col_name], errors="coerce").reindex(index)


def _safe_ratio(numer, denom):
    denom_valid = denom.where(denom > 0)
    return numer / denom_valid


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def compute_derived_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    attack_col = "Successful attacking actions per 90"
    age_col = "age"
    attack = _get_series(df, attack_col, idx)
    age = df[age_col] if age_col in df.columns else None

    if attack is not None and age is not None:
        grp_key = age
        g = attack.groupby(grp_key)
        grp_mean = g.transform("mean")
        grp_std = g.transform("std")
        grp_count = g.transform("count")
        grp_std = grp_std.where((grp_std > 0) & (grp_count >= 5))
        z = (attack - grp_mean) / grp_std
        z = z.where(attack.notna() & age.notna())
        out["succ_attacking_actions_z_within_age"] = z
    else:
        out["succ_attacking_actions_z_within_age"] = _nan_series(idx)

    p_box = _get_series(df, "Passes to penalty area per 90", idx)
    p_box_acc = _get_series(df, "Accurate passes to penalty area, %", idx)
    if p_box is not None and p_box_acc is not None:
        out["successful_passes_to_box_per90"] = p_box * (p_box_acc / 100.0)
    else:
        out["successful_passes_to_box_per90"] = _nan_series(idx)

    crosses = _get_series(df, "Crosses per 90", idx)
    deep_cross = _get_series(df, "Deep completed crosses per 90", idx)
    if crosses is not None and deep_cross is not None:
        out["deep_cross_yield_share"] = _safe_ratio(deep_cross, crosses)
    else:
        out["deep_cross_yield_share"] = _nan_series(idx)

    duels = _get_series(df, "Duels per 90", idx)
    aerial = _get_series(df, "Aerial duels per 90", idx)
    if duels is not None and aerial is not None:
        out["aerial_duel_share_of_duel_load"] = _safe_ratio(aerial, duels)
    else:
        out["aerial_duel_share_of_duel_load"] = _nan_series(idx)

    dribbles = _get_series(df, "Dribbles per 90", idx)
    drib_pct = _get_series(df, "Successful dribbles, %", idx)
    if dribbles is not None and drib_pct is not None:
        out["successful_dribbles_per90"] = dribbles * (drib_pct / 100.0)
    else:
        out["successful_dribbles_per90"] = _nan_series(idx)

    shots = _get_series(df, "Shots per 90", idx)
    shot_assists = _get_series(df, "Shot assists per 90", idx)
    if shots is not None and shot_assists is not None:
        out["shot_assisted_share"] = _safe_ratio(shot_assists, shots)
    else:
        out["shot_assisted_share"] = _nan_series(idx)

    a1 = _get_series(df, "Assists per 90", idx)
    a2 = _get_series(df, "Second assists per 90", idx)
    a3 = _get_series(df, "Third assists per 90", idx)
    if a1 is not None and a2 is not None and a3 is not None:
        total_chain = a1 + a2 + a3
        later = a2 + a3
        out["assist_chain_depth_share"] = _safe_ratio(later, total_chain)
    else:
        out["assist_chain_depth_share"] = _nan_series(idx)

    passes = _get_series(df, "Passes per 90", idx)
    fwd_passes = _get_series(df, "Forward passes per 90", idx)
    if passes is not None and fwd_passes is not None:
        out["forward_pass_directness"] = _safe_ratio(fwd_passes, passes)
    else:
        out["forward_pass_directness"] = _nan_series(idx)

    fouls_suf = _get_series(df, "Fouls suffered per 90", idx)
    fouls = _get_series(df, "Fouls per 90", idx)
    if fouls_suf is not None and fouls is not None:
        out["fouls_suffered_share"] = _safe_ratio(fouls_suf, fouls_suf + fouls)
    else:
        out["fouls_suffered_share"] = _nan_series(idx)

    return out