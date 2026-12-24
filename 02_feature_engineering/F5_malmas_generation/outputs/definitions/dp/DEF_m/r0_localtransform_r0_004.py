def _present(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_div(num, den):
    den = den.where(den != 0)
    res = num / den
    return res.where(np.isfinite(res))


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. def_duel_win_mean_observed
    def_duel_cols = ["Defensive duels won, %_s1", "Defensive duels won, %_s2",
                     "Defensive duels won, %_s3", "Defensive duels won, %_s4",
                     "Defensive duels won, %_s5"]
    if _present(df, def_duel_cols):
        block = pd.concat([_num(df, c) for c in def_duel_cols], axis=1)
        out["def_duel_win_mean_observed"] = block.mean(axis=1, skipna=True)
    else:
        out["def_duel_win_mean_observed"] = _nan_series(df)

    # 2. def_duel_win_trend_slope (t = 0, -1, -2, -3, -4 for s1..s5)
    if _present(df, def_duel_cols):
        Y = pd.concat([_num(df, c) for c in def_duel_cols], axis=1).to_numpy(dtype="float64")
        t = np.array([0.0, -1.0, -2.0, -3.0, -4.0])
        mask = ~np.isnan(Y)
        Yz = np.where(mask, Y, 0.0)
        mf = mask.astype("float64")
        n = mf.sum(axis=1)
        St = (mf * t).sum(axis=1)
        Sy = Yz.sum(axis=1)
        Sty = (Yz * t).sum(axis=1)
        Stt = (mf * t ** 2).sum(axis=1)
        denom = n * Stt - St ** 2
        valid = (n >= 2) & (denom > 0)
        safe_denom = np.where(valid, denom, 1.0)
        slope = np.where(valid, (n * Sty - St * Sy) / safe_denom, np.nan)
        out["def_duel_win_trend_slope"] = pd.Series(slope, index=df.index, dtype="float64")
    else:
        out["def_duel_win_trend_slope"] = _nan_series(df)

    # 3. division_step_change
    if _present(df, ["tier_s1", "tier_d"]):
        out["division_step_change"] = _num(df, "tier_s1") - _num(df, "tier_d")
    else:
        out["division_step_change"] = _nan_series(df)

    # 4. club_standing_change
    if _present(df, ["club_tier_s1", "club_tier_d"]):
        out["club_standing_change"] = _num(df, "club_tier_s1") - _num(df, "club_tier_d")
    else:
        out["club_standing_change"] = _nan_series(df)

    # 5. interception_consistency_cv
    int_cols = ["PAdj Interceptions_s1", "PAdj Interceptions_s2", "PAdj Interceptions_s3",
                "PAdj Interceptions_s4", "PAdj Interceptions_s5"]
    if _present(df, int_cols):
        block = pd.concat([_num(df, c) for c in int_cols], axis=1)
        cnt = block.notna().sum(axis=1)
        mean = block.mean(axis=1, skipna=True)
        std = block.std(axis=1, skipna=True, ddof=1)
        cv = _safe_div(std, mean)
        out["interception_consistency_cv"] = cv.where(cnt >= 2)
    else:
        out["interception_consistency_cv"] = _nan_series(df)

    # 6. minutes_per_appearance_s1
    if _present(df, ["minutes_s1", "matches_s1"]):
        out["minutes_per_appearance_s1"] = _safe_div(_num(df, "minutes_s1"), _num(df, "matches_s1"))
    else:
        out["minutes_per_appearance_s1"] = _nan_series(df)

    # 7. injury_days_mean_observed
    inj_cols = ["inj_days_out_s1", "inj_days_out_s2", "inj_days_out_s3",
                "inj_days_out_s4", "inj_days_out_s5"]
    if _present(df, inj_cols):
        block = pd.concat([_num(df, c) for c in inj_cols], axis=1)
        out["injury_days_mean_observed"] = block.mean(axis=1, skipna=True)
    else:
        out["injury_days_mean_observed"] = _nan_series(df)

    # 8. defensive_share_of_duels_s1
    if _present(df, ["Defensive duels per 90_s1", "Duels per 90_s1"]):
        out["defensive_share_of_duels_s1"] = _safe_div(
            _num(df, "Defensive duels per 90_s1"), _num(df, "Duels per 90_s1"))
    else:
        out["defensive_share_of_duels_s1"] = _nan_series(df)

    # 9. progressive_passing_mean_observed
    prog_cols = ["Progressive passes per 90_s1", "Progressive passes per 90_s2",
                 "Progressive passes per 90_s3", "Progressive passes per 90_s4",
                 "Progressive passes per 90_s5"]
    if _present(df, prog_cols):
        block = pd.concat([_num(df, c) for c in prog_cols], axis=1)
        out["progressive_passing_mean_observed"] = block.mean(axis=1, skipna=True)
    else:
        out["progressive_passing_mean_observed"] = _nan_series(df)

    # 10. market_value_momentum_log_ratio
    if _present(df, ["mv_pre_transfer_eur", "mv_season_start_eur_s1"]):
        pre = _num(df, "mv_pre_transfer_eur")
        start = _num(df, "mv_season_start_eur_s1")
        valid = (pre > 0) & (start > 0)
        ratio = pre.where(valid) / start.where(valid)
        out["market_value_momentum_log_ratio"] = np.log(ratio.where(ratio > 0))
    else:
        out["market_value_momentum_log_ratio"] = _nan_series(df)

    return out