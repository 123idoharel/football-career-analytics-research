def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _missing_cols(df, cols):
    return [c for c in cols if c not in df.columns]


def _group_pct_rank(values, groups, valid):
    n = len(values)
    out = np.full(n, np.nan, dtype=float)
    valid_arr = np.asarray(valid, dtype=bool)
    if not valid_arr.any():
        return out
    tmp = pd.DataFrame({
        "v": np.asarray(values, dtype=float)[valid_arr],
        "g": np.asarray(groups)[valid_arr],
    })
    tmp["r"] = tmp.groupby("g")["v"].rank(pct=True)
    tmp["n"] = tmp.groupby("g")["v"].transform("size")
    tmp.loc[tmp["n"] <= 1, "r"] = np.nan
    out[np.flatnonzero(valid_arr)] = tmp["r"].to_numpy(dtype=float)
    return out


def _age_phase(age):
    phase = pd.Series(np.nan, index=age.index, dtype=object)
    phase[age < 23] = "pre_peak"
    phase[(age >= 23) & (age <= 28)] = "peak"
    phase[age > 28] = "post_peak"
    return phase


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. creation_share_of_expected_involvement
    name = "creation_share_of_expected_involvement"
    req = ["xA per 90", "xG per 90"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        xa = _numeric_col(df, "xA per 90")
        xg = _numeric_col(df, "xG per 90")
        total = (xg + xa).where((xg + xa) > 0)
        out[name] = (xa / total).where(xa.notna() & xg.notna())

    # 2. market_vs_output_rank_gap
    name = "market_vs_output_rank_gap"
    req = ["mv_end_eur", "xG per 90", "tier"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        mv = _numeric_col(df, "mv_end_eur")
        xg = _numeric_col(df, "xG per 90")
        tier = df["tier"]
        valid = (mv.notna() & xg.notna() & tier.notna()).to_numpy()
        mv_rank = _group_pct_rank(mv, tier, valid)
        xg_rank = _group_pct_rank(xg, tier, valid)
        out[name] = mv_rank - xg_rank

    # 3. successful_dribbles_per90
    name = "successful_dribbles_per90"
    req = ["Dribbles per 90", "Successful dribbles, %"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        dpg = _numeric_col(df, "Dribbles per 90")
        sr = _numeric_col(df, "Successful dribbles, %")
        out[name] = dpg * sr / 100.0

    # 4. dribble_volume_pct_rank_within_tier
    name = "dribble_volume_pct_rank_within_tier"
    req = ["Dribbles per 90", "tier"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        dpg = _numeric_col(df, "Dribbles per 90")
        tier = df["tier"]
        valid = (dpg.notna() & tier.notna()).to_numpy()
        out[name] = _group_pct_rank(dpg, tier, valid)

    # 5. defensive_duels_won_per90
    name = "defensive_duels_won_per90"
    req = ["Defensive duels per 90", "Defensive duels won, %"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        dd = _numeric_col(df, "Defensive duels per 90")
        ddw = _numeric_col(df, "Defensive duels won, %")
        out[name] = dd * ddw / 100.0

    # 6. single_spell_share_of_injury_days
    name = "single_spell_share_of_injury_days"
    req = ["inj_max_days", "inj_days_out"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        imax = _numeric_col(df, "inj_max_days")
        iout = _numeric_col(df, "inj_days_out")
        den = iout.where(iout > 0)
        out[name] = imax / den

    # 7. is_designated_penalty_taker
    name = "is_designated_penalty_taker"
    req = ["Penalties taken"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        pt = _numeric_col(df, "Penalties taken")
        flag = (pt > 0).astype(float)
        out[name] = flag.where(pt.notna())

    # 8. take_on_to_offensive_duel_ratio
    name = "take_on_to_offensive_duel_ratio"
    req = ["Dribbles per 90", "Offensive duels per 90"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        dpg = _numeric_col(df, "Dribbles per 90")
        odp = _numeric_col(df, "Offensive duels per 90")
        den = odp.where(odp > 0)
        out[name] = dpg / den

    # 9. career_phase_by_competitive_cell
    name = "career_phase_by_competitive_cell"
    req = ["age", "tier", "club_tier"]
    if _missing_cols(df, req):
        out[name] = np.nan
    else:
        age = _numeric_col(df, "age")
        phase = _age_phase(age)
        tier = df["tier"].astype(object)
        club_tier = df["club_tier"].astype(object)
        key = phase.astype(object) + "_" + tier.astype(str) + "_" + club_tier.astype(str)
        any_missing = age.isna() | df["tier"].isna() | df["club_tier"].isna()
        out[name] = key.where(~any_missing)

    return out