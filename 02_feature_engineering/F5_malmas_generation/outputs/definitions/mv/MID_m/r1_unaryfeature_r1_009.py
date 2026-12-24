def _to_numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _slot_frame(df, cols):
    present = [c for c in cols if c in df.columns]
    if not present:
        return None
    return pd.concat(
        [pd.to_numeric(df[c], errors="coerce").astype("float64") for c in present],
        axis=1,
    )


def _safe_log_positive(series):
    positive = series.where(series > 0)
    return np.log(positive)


def _safe_ratio(numerator, denominator):
    denom_pos = denominator.where(denominator > 0)
    return numerator / denom_pos


def derive_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # 1. log_mv_season_end_level_s1
    mv = _to_numeric_series(df, "mv_season_end_eur_s1")
    if mv is None:
        out["log_mv_season_end_level_s1"] = _nan_series(idx)
    else:
        out["log_mv_season_end_level_s1"] = _safe_log_positive(mv)

    # 2. finishing_over_expectation_s1
    goals = _to_numeric_series(df, "Goals per 90_s1")
    xg = _to_numeric_series(df, "xG per 90_s1")
    if goals is None or xg is None:
        out["finishing_over_expectation_s1"] = _nan_series(idx)
    else:
        out["finishing_over_expectation_s1"] = goals - xg

    # 3. xG_per90_observed_mean
    xg_slots = _slot_frame(
        df,
        ["xG per 90_s1", "xG per 90_s2", "xG per 90_s3", "xG per 90_s4", "xG per 90_s5"],
    )
    if xg_slots is None:
        out["xG_per90_observed_mean"] = _nan_series(idx)
    else:
        out["xG_per90_observed_mean"] = xg_slots.mean(axis=1, skipna=True)

    # 4. xA_per_key_pass_s1
    xa = _to_numeric_series(df, "xA per 90_s1")
    kp = _to_numeric_series(df, "Key passes per 90_s1")
    if xa is None or kp is None:
        out["xA_per_key_pass_s1"] = _nan_series(idx)
    else:
        out["xA_per_key_pass_s1"] = _safe_ratio(xa, kp)

    # 5. progression_share_s1
    prog = _to_numeric_series(df, "Progressive passes per 90_s1")
    passes = _to_numeric_series(df, "Passes per 90_s1")
    if prog is None or passes is None:
        out["progression_share_s1"] = _nan_series(idx)
    else:
        out["progression_share_s1"] = _safe_ratio(prog, passes)

    # 6. dribble_success_volatility
    drib_slots = _slot_frame(
        df,
        [
            "Successful dribbles, %_s1",
            "Successful dribbles, %_s2",
            "Successful dribbles, %_s3",
            "Successful dribbles, %_s4",
            "Successful dribbles, %_s5",
        ],
    )
    if drib_slots is None:
        out["dribble_success_volatility"] = _nan_series(idx)
    else:
        counts = drib_slots.notna().sum(axis=1)
        vol = drib_slots.std(axis=1, ddof=0, skipna=True)
        out["dribble_success_volatility"] = vol.where(counts >= 2)

    # 7. aerial_duel_win_rate_observed_mean
    aerial_slots = _slot_frame(
        df,
        [
            "Aerial duels won, %_s1",
            "Aerial duels won, %_s2",
            "Aerial duels won, %_s3",
            "Aerial duels won, %_s4",
            "Aerial duels won, %_s5",
        ],
    )
    if aerial_slots is None:
        out["aerial_duel_win_rate_observed_mean"] = _nan_series(idx)
    else:
        out["aerial_duel_win_rate_observed_mean"] = aerial_slots.mean(axis=1, skipna=True)

    # 8. age_band_ordinal_s1
    age = _to_numeric_series(df, "age_s1")
    if age is None:
        out["age_band_ordinal_s1"] = _nan_series(idx)
    else:
        conditions = [
            age < 21,
            (age >= 21) & (age < 25),
            (age >= 25) & (age < 30),
            age >= 30,
        ]
        choices = [1.0, 2.0, 3.0, 4.0]
        out["age_band_ordinal_s1"] = np.select(conditions, choices, default=np.nan).astype("float64")

    # 9. log_minutes_s1
    minutes = _to_numeric_series(df, "minutes_s1")
    if minutes is None:
        out["log_minutes_s1"] = _nan_series(idx)
    else:
        out["log_minutes_s1"] = _safe_log_positive(minutes)

    # 10. yellow_cards_per90_observed_mean
    yc_slots = _slot_frame(
        df,
        [
            "Yellow cards per 90_s1",
            "Yellow cards per 90_s2",
            "Yellow cards per 90_s3",
            "Yellow cards per 90_s4",
            "Yellow cards per 90_s5",
        ],
    )
    if yc_slots is None:
        out["yellow_cards_per90_observed_mean"] = _nan_series(idx)
    else:
        out["yellow_cards_per90_observed_mean"] = yc_slots.mean(axis=1, skipna=True)

    return out