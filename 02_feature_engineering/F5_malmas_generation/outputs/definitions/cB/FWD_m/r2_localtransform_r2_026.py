def _get_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(num, denom, require_positive=True):
    num = pd.to_numeric(num, errors="coerce")
    denom = pd.to_numeric(denom, errors="coerce")
    if require_positive:
        denom = denom.where(denom > 0)
    return num / denom


def _scaled_product(volume, pct):
    volume = pd.to_numeric(volume, errors="coerce")
    pct = pd.to_numeric(pct, errors="coerce")
    return volume * (pct / 100.0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    prog = _get_col(df, "Progressive passes per 90_s1")
    passes = _get_col(df, "Passes per 90_s1")
    out["progressive_pass_share_s1"] = _safe_ratio(prog, passes)

    aerial = _get_col(df, "Aerial duels per 90_s1")
    aerial_pct = _get_col(df, "Aerial duels won, %_s1")
    out["aerial_duels_won_per90_s1"] = _scaled_product(aerial, aerial_pct)

    goals = _get_col(df, "Goals per 90_s1")
    box_touches = _get_col(df, "Touches in box per 90_s1")
    out["box_touch_conversion_s1"] = _safe_ratio(goals, box_touches)

    drib_pct = _get_col(df, "Successful dribbles, %_s1")
    dribbles = _get_col(df, "Dribbles per 90_s1")
    out["successful_dribbles_per90_s1"] = _scaled_product(dribbles, drib_pct)

    mv = _get_col(df, "mv_start_eur_s1")
    peak_fee = _get_col(df, "tm_prior_max_fee_eur_s1")
    out["valuation_to_peak_fee_ratio_s1"] = _safe_ratio(mv, peak_fee)

    def_duels = _get_col(df, "Defensive duels per 90_s1")
    def_pct = _get_col(df, "Defensive duels won, %_s1")
    out["defensive_duels_won_per90_s1"] = _scaled_product(def_duels, def_pct)

    attack_cols = [f"Successful attacking actions per 90_s{k}" for k in range(1, 6)]
    attack_df = pd.DataFrame(
        {c: _get_col(df, c) for c in attack_cols}, index=df.index
    )
    out["attacking_actions_mean_observed"] = attack_df.mean(axis=1, skipna=True)

    shot_assists = _get_col(df, "Shot assists per 90_s1")
    shots = _get_col(df, "Shots per 90_s1")
    out["shot_assists_per_shot_s1"] = _safe_ratio(shot_assists, shots)

    return out