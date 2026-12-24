_SLOTS = [1, 2, 3, 4, 5]


def _slot_frame(df, prefix, slots=_SLOTS):
    cols = {}
    for k in slots:
        col = f"{prefix}_s{k}"
        if col in df.columns:
            cols[f"s{k}"] = pd.to_numeric(df[col], errors="coerce").astype(float)
        else:
            cols[f"s{k}"] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(cols, index=df.index)


def _single_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # interceptions_per90_dispersion
    interc = _slot_frame(df, "Interceptions per 90")
    out["interceptions_per90_dispersion"] = interc.std(axis=1, ddof=1, skipna=True)
    out.loc[interc.notna().sum(axis=1) < 2, "interceptions_per90_dispersion"] = np.nan

    # defensive_duel_success_dispersion
    duels = _slot_frame(df, "Defensive duels won, %")
    out["defensive_duel_success_dispersion"] = duels.std(axis=1, ddof=1, skipna=True)
    out.loc[duels.notna().sum(axis=1) < 2, "defensive_duel_success_dispersion"] = np.nan

    # injury_free_season_share
    inj = _slot_frame(df, "inj_days_out")
    observed = inj.notna()
    indicator = (inj == 0).astype(float).where(observed)
    out["injury_free_season_share"] = indicator.mean(axis=1, skipna=True)

    # log10_market_value_pre_transfer
    mv = _single_column(df, "mv_pre_transfer_eur")
    out["log10_market_value_pre_transfer"] = np.log10(mv.where(mv > 0))

    # passing_security_mean
    passing = _slot_frame(df, "Accurate passes, %")
    out["passing_security_mean"] = passing.mean(axis=1, skipna=True)

    # age_distance_from_peak_s1
    age = _single_column(df, "age_s1")
    out["age_distance_from_peak_s1"] = (age - 26).abs()

    # aerial_duel_success_mean
    aerial = _slot_frame(df, "Aerial duels won, %")
    out["aerial_duel_success_mean"] = aerial.mean(axis=1, skipna=True)

    # pass_length_mean
    pass_len = _slot_frame(df, "Average pass length, m")
    out["pass_length_mean"] = pass_len.mean(axis=1, skipna=True)

    return out