def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_frame(df, prefix, slots=range(1, 6)):
    return pd.DataFrame(
        {f"{prefix}_s{k}": _numeric_col(df, f"{prefix}_s{k}") for k in slots},
        index=df.index,
    )


def _safe_divide(num, den):
    num = pd.to_numeric(num, errors="coerce")
    den = pd.to_numeric(den, errors="coerce")
    valid = num.notna() & den.notna() & (den != 0)
    safe_den = den.where(valid, 1.0)
    safe_num = num.where(valid, 0.0)
    out = safe_num / safe_den
    return out.where(valid, np.nan)


def _xg_trend_slopes(xg_slots):
    values = xg_slots.to_numpy(dtype="float64")
    ks = np.arange(1, values.shape[1] + 1)
    result = np.full(values.shape[0], np.nan)
    for i in range(values.shape[0]):
        row = values[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            t = -ks[mask].astype("float64")
            y = row[mask]
            result[i] = np.polyfit(t, y, 1)[0]
    return pd.Series(result, index=xg_slots.index)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. division_step_at_move
    tier_d = _numeric_col(df, "tier_d")
    tier_s1 = _numeric_col(df, "tier_s1")
    out["division_step_at_move"] = tier_d - tier_s1

    # 2. xg_per90_trend_slope
    xg_slots = _slot_frame(df, "xG per 90")
    out["xg_per90_trend_slope"] = _xg_trend_slopes(xg_slots)

    # 3. finishing_overperformance_s1
    goals_s1 = _numeric_col(df, "Goals per 90_s1")
    xg_s1 = _numeric_col(df, "xG per 90_s1")
    out["finishing_overperformance_s1"] = goals_s1 - xg_s1

    # 4. chance_quality_per_key_pass_s1
    xa_s1 = _numeric_col(df, "xA per 90_s1")
    kp_s1 = _numeric_col(df, "Key passes per 90_s1")
    out["chance_quality_per_key_pass_s1"] = _safe_divide(xa_s1, kp_s1)

    # 5. regular_starter_share
    minutes = _slot_frame(df, "minutes")
    observed = minutes.notna().sum(axis=1)
    regular = (minutes >= 1500).sum(axis=1)
    share = regular / observed.where(observed > 0, np.nan)
    out["regular_starter_share"] = share.where(observed > 0, np.nan)

    # 6. mean_injury_days_per_observed_season
    inj_days = _slot_frame(df, "inj_days_out")
    out["mean_injury_days_per_observed_season"] = inj_days.mean(axis=1, skipna=True)

    # 7. valuation_momentum_log_ratio
    mv_pre = _numeric_col(df, "mv_pre_transfer_eur")
    mv_start = _numeric_col(df, "mv_season_start_eur_s1")
    valid = (mv_pre > 0) & (mv_start > 0)
    ratio = _safe_divide(mv_pre, mv_start)
    safe_ratio = ratio.where(valid, 1.0)
    out["valuation_momentum_log_ratio"] = np.log(safe_ratio).where(valid, np.nan)

    # 8. club_standing_change_at_move
    club_d = _numeric_col(df, "club_tier_d")
    club_s1 = _numeric_col(df, "club_tier_s1")
    out["club_standing_change_at_move"] = club_s1 - club_d

    # 9. dribble_success_volatility
    dribble = _slot_frame(df, "Successful dribbles, %")
    dribble_count = dribble.notna().sum(axis=1)
    dribble_std = dribble.std(axis=1, ddof=0, skipna=True)
    out["dribble_success_volatility"] = dribble_std.where(dribble_count >= 2, np.nan)

    # 10. box_arrival_to_shot_ratio_recent_mean
    touches = _slot_frame(df, "Touches in box per 90")
    shots = _slot_frame(df, "Shots per 90")
    touches_mean = touches.mean(axis=1, skipna=True)
    shots_mean = shots.mean(axis=1, skipna=True)
    out["box_arrival_to_shot_ratio_recent_mean"] = _safe_divide(touches_mean, shots_mean)

    return out