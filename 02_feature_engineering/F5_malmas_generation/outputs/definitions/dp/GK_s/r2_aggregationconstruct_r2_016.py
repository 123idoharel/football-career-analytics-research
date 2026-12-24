def _numeric_col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _missing_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _band(values, bins, labels):
    conditions = []
    choices = []
    for (low, high), label in zip(bins, labels):
        cond = pd.Series(True, index=values.index)
        if low is not None:
            cond &= values >= low
        if high is not None:
            cond &= values < high
        conditions.append(cond.fillna(False).to_numpy())
        choices.append(label)
    result = np.select(conditions, choices, default=np.nan)
    return pd.Series(result, index=values.index, dtype="object")


def _peer_deviation(df, metric, group_col):
    values = _numeric_col(df, metric)
    groups = df[group_col] if group_col in df.columns else None
    if values is None or groups is None:
        return _missing_series(df.index)
    peer_mean = values.groupby(groups).transform("mean")
    return values - peer_mean


def derive_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # 1. Goals conceded from on-target shots not saved
    shots_against = _numeric_col(df, "Shots against per 90")
    save_rate = _numeric_col(df, "Save rate, %")
    if shots_against is not None and save_rate is not None:
        valid_save = save_rate.between(0, 100)
        out["goals_conceded_from_on_target_shots_per_90"] = (
            shots_against * (1 - save_rate / 100).where(valid_save)
        )
    else:
        out["goals_conceded_from_on_target_shots_per_90"] = _missing_series(idx)

    # 2. Conceded goals vs club tier peers
    out["conceded_goals_vs_club_tier_peers"] = _peer_deviation(
        df, "Conceded goals per 90", "club_tier"
    )

    # 3. Short/medium pass accuracy vs club tier peers
    out["short_pass_accuracy_vs_club_tier_peers"] = _peer_deviation(
        df, "Accurate short / medium passes, %", "club_tier"
    )

    # 4. Aerial duels vs club tier peers
    out["aerial_duels_vs_club_tier_peers"] = _peer_deviation(
        df, "Aerial duels per 90", "club_tier"
    )

    # 5. Successful long passes per 90
    long_passes = _numeric_col(df, "Long passes per 90")
    long_acc = _numeric_col(df, "Accurate long passes, %")
    if long_passes is not None and long_acc is not None:
        out["successful_long_passes_per_90"] = long_passes * long_acc / 100
    else:
        out["successful_long_passes_per_90"] = _missing_series(idx)

    # 6. Injury spell concentration
    inj_max = _numeric_col(df, "inj_max_days")
    inj_total = _numeric_col(df, "inj_days_out")
    if inj_max is not None and inj_total is not None:
        out["injury_spell_concentration"] = inj_max / inj_total.where(inj_total > 0)
    else:
        out["injury_spell_concentration"] = _missing_series(idx)

    # 7. Forward pass share of passes
    fwd = _numeric_col(df, "Forward passes per 90")
    passes = _numeric_col(df, "Passes per 90")
    if fwd is not None and passes is not None:
        out["forward_pass_share_of_passes"] = fwd / passes.where(passes > 0)
    else:
        out["forward_pass_share_of_passes"] = _missing_series(idx)

    # 8. Aerial duel involvement band
    aerial = _numeric_col(df, "Aerial duels per 90")
    if aerial is not None:
        out["aerial_duel_involvement_band"] = _band(
            aerial,
            bins=[(None, 0.37), (0.37, 0.71), (0.71, None)],
            labels=["low", "mid", "high"],
        )
    else:
        out["aerial_duel_involvement_band"] = pd.Series(
            np.nan, index=idx, dtype="object"
        )

    # 9. Market value band at season start
    mv = _numeric_col(df, "mv_season_start_eur")
    if mv is not None:
        out["market_value_band_season_start"] = _band(
            mv,
            bins=[(None, 50000), (50000, 500000), (500000, 1000000), (1000000, None)],
            labels=["under_50k", "mid_50k_to_500k", "high_500k_to_1m", "elite_1m_plus"],
        )
    else:
        out["market_value_band_season_start"] = pd.Series(
            np.nan, index=idx, dtype="object"
        )

    return out