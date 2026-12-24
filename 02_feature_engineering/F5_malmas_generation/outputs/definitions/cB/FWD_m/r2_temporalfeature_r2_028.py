def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    valid = numerator.notna() & denominator.notna() & (denominator > 0)
    out = pd.Series(np.nan, index=numerator.index, dtype="float64")
    out.loc[valid] = numerator.loc[valid] / denominator.loc[valid]
    return out


def _shots_trend_slope(df):
    slots = [1, 2, 3, 4, 5]
    Y = np.column_stack(
        [_get_numeric_column(df, f"Shots per 90_s{k}").to_numpy() for k in slots]
    )
    observed = ~np.isnan(Y)
    X = np.array([-float(k) for k in slots], dtype="float64")

    Xm = np.where(observed, X[None, :], 0.0)
    Ym = np.where(observed, Y, 0.0)

    n = observed.sum(axis=1).astype("float64")
    Sx = Xm.sum(axis=1)
    Sy = Ym.sum(axis=1)
    Sxy = (Xm * Ym).sum(axis=1)
    Sxx = (Xm * Xm).sum(axis=1)

    denom = n * Sxx - Sx ** 2
    numer = n * Sxy - Sx * Sy

    valid = (n >= 2) & (denom > 0)
    slope = np.full(len(df), np.nan, dtype="float64")
    slope[valid] = numer[valid] / denom[valid]
    return pd.Series(slope, index=df.index, dtype="float64")


def _market_premium_log(df):
    mv = _get_numeric_column(df, "mv_end_eur_s1")
    fee = _get_numeric_column(df, "tm_prior_last_paid_fee_eur_s1")
    valid = mv.notna() & fee.notna() & (mv > 0) & (fee > 0)
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    out.loc[valid] = np.log(mv.loc[valid]) - np.log(fee.loc[valid])
    return out


def _injury_longest_spell_share(df):
    max_days = _get_numeric_column(df, "inj_max_days_s1")
    total_days = _get_numeric_column(df, "inj_days_out_s1")
    return _safe_ratio(max_days, total_days)


def _aerial_share_of_duels(df):
    aerial = _get_numeric_column(df, "Aerial duels per 90_s1")
    duels = _get_numeric_column(df, "Duels per 90_s1")
    return _safe_ratio(aerial, duels)


def _duel_balance(df):
    offense = _get_numeric_column(df, "Offensive duels won, %_s1")
    defense = _get_numeric_column(df, "Defensive duels won, %_s1")
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    valid = offense.notna() & defense.notna()
    out.loc[valid] = offense.loc[valid] - defense.loc[valid]
    return out


def _penetrative_pass_share(df):
    final_third = _get_numeric_column(df, "Passes to final third per 90_s1")
    passes = _get_numeric_column(df, "Passes per 90_s1")
    return _safe_ratio(final_third, passes)


def _box_touch_to_shot_ratio(df):
    shots = _get_numeric_column(df, "Shots per 90_s1")
    box_touches = _get_numeric_column(df, "Touches in box per 90_s1")
    return _safe_ratio(shots, box_touches)


def _carry_to_progression_ratio(df):
    progressive = _get_numeric_column(df, "Progressive runs per 90_s1")
    dribbles = _get_numeric_column(df, "Dribbles per 90_s1")
    return _safe_ratio(progressive, dribbles)


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result["shots_per90_trend_slope"] = _shots_trend_slope(df)
    result["market_premium_over_last_fee_log_s1"] = _market_premium_log(df)
    result["injury_longest_spell_share_s1"] = _injury_longest_spell_share(df)
    result["aerial_share_of_duels_s1"] = _aerial_share_of_duels(df)
    result["duel_balance_offense_minus_defense_s1"] = _duel_balance(df)
    result["penetrative_pass_share_s1"] = _penetrative_pass_share(df)
    result["box_touch_to_shot_ratio_s1"] = _box_touch_to_shot_ratio(df)
    result["carry_to_progression_ratio_s1"] = _carry_to_progression_ratio(df)
    return result