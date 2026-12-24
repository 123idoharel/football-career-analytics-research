def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _rank_pct_within_group(values, groups):
    result = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & groups.notna()
    if valid.any():
        v = values[valid]
        g = groups[valid]

        def _rank(s):
            if s.count() > 1:
                return s.rank(pct=True)
            return pd.Series(np.nan, index=s.index, dtype=float)

        ranked = v.groupby(g).transform(_rank)
        result.loc[valid] = ranked.astype(float)
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # successful_passes_to_penalty_area_per90
    pen_per90 = _get_numeric(df, "Passes to penalty area per 90")
    pen_acc = _get_numeric(df, "Accurate passes to penalty area, %")
    out["successful_passes_to_penalty_area_per90"] = pen_per90 * pen_acc / 100

    # successful_final_third_entries_pct_rank_within_tier
    ft_per90 = _get_numeric(df, "Passes to final third per 90")
    ft_acc = _get_numeric(df, "Accurate passes to final third, %")
    ft_success = ft_per90 * ft_acc / 100
    if "tier" in df.columns:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index)
    out["successful_final_third_entries_pct_rank_within_tier"] = _rank_pct_within_group(
        ft_success, tier
    )

    # progressive_carry_share
    runs = _get_numeric(df, "Progressive runs per 90")
    prog_passes = _get_numeric(df, "Progressive passes per 90")
    denom = runs + prog_passes
    out["progressive_carry_share"] = runs / denom.where(denom > 0)

    # defensive_duels_won_per90
    def_per90 = _get_numeric(df, "Defensive duels per 90")
    def_won = _get_numeric(df, "Defensive duels won, %")
    out["defensive_duels_won_per90"] = def_per90 * def_won / 100

    # successful_crosses_per90
    crosses = _get_numeric(df, "Crosses per 90")
    cross_acc = _get_numeric(df, "Accurate crosses, %")
    out["successful_crosses_per90"] = crosses * cross_acc / 100

    # shots_on_target_per90
    shots = _get_numeric(df, "Shots per 90")
    sot = _get_numeric(df, "Shots on target, %")
    out["shots_on_target_per90"] = shots * sot / 100

    # injury_concentration_share
    inj_max = _get_numeric(df, "inj_max_days")
    inj_total = _get_numeric(df, "inj_days_out")
    out["injury_concentration_share"] = inj_max / inj_total.where(inj_total > 0)

    # offensive_duels_won_per90
    off_per90 = _get_numeric(df, "Offensive duels per 90")
    off_won = _get_numeric(df, "Offensive duels won, %")
    out["offensive_duels_won_per90"] = off_per90 * off_won / 100

    return out