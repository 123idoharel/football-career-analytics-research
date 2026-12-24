def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def derive_features(df):
    feats = {}

    # club_level_step_s1
    feats["club_level_step_s1"] = (
        _num(df, "club_tier_s1") - _num(df, "club_tier_d")
    )

    # save_rate_recent_vs_history
    sr_cols = [
        "Save rate, %_s1", "Save rate, %_s2", "Save rate, %_s3",
        "Save rate, %_s4", "Save rate, %_s5",
    ]
    sr_s1 = _num(df, sr_cols[0])
    sr_older = pd.concat([_num(df, c) for c in sr_cols[1:]], axis=1)
    sr_older_mean = sr_older.mean(axis=1, skipna=True)
    sr_valid = sr_s1.notna() & sr_older.notna().any(axis=1)
    feats["save_rate_recent_vs_history"] = (sr_s1 - sr_older_mean).where(sr_valid)

    # valuation_momentum_s1
    mv_pre = _num(df, "mv_pre_transfer_eur")
    mv_start = _num(df, "mv_season_start_eur_s1").where(lambda x: x > 0)
    feats["valuation_momentum_s1"] = mv_pre / mv_start

    # league_tier_step_s1
    feats["league_tier_step_s1"] = _num(df, "tier_s1") - _num(df, "tier_d")

    # conceded_minus_xg_against_s1
    feats["conceded_minus_xg_against_s1"] = (
        _num(df, "Conceded goals per 90_s1") - _num(df, "xG against per 90_s1")
    )

    # minutes_per_available_day_s1
    minutes = _num(df, "minutes_s1")
    inj_capped = _num(df, "inj_days_out_s1").clip(upper=365)
    avail_days = (365 - inj_capped).where(lambda x: x > 0)
    feats["minutes_per_available_day_s1"] = minutes / avail_days

    # aerial_duel_win_rate_recency_weighted
    aerial_cols = [
        "Aerial duels won, %_s1", "Aerial duels won, %_s2",
        "Aerial duels won, %_s3", "Aerial duels won, %_s4",
        "Aerial duels won, %_s5",
    ]
    weighted_num = pd.Series(0.0, index=df.index, dtype=float)
    weight_den = pd.Series(0.0, index=df.index, dtype=float)
    for k, c in enumerate(aerial_cols, start=1):
        w = 0.6 ** (k - 1)
        v = _num(df, c)
        obs = v.notna()
        weighted_num = weighted_num + v.fillna(0.0) * w
        weight_den = weight_den + obs.astype(float) * w
    feats["aerial_duel_win_rate_recency_weighted"] = (
        weighted_num / weight_den.where(weight_den > 0)
    )

    out = pd.DataFrame(feats, index=df.index)
    return out[[
        "club_level_step_s1",
        "save_rate_recent_vs_history",
        "valuation_momentum_s1",
        "league_tier_step_s1",
        "conceded_minus_xg_against_s1",
        "minutes_per_available_day_s1",
        "aerial_duel_win_rate_recency_weighted",
    ]]