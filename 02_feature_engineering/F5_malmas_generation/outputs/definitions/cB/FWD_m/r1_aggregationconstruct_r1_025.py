SLOTS = (1, 2, 3, 4, 5)


def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot(df, base, k):
    return _numeric_col(df, f"{base}_s{k}")


def _strip_slot_suffix(name):
    if len(name) > 3 and name[-3:-1] == "_s" and name[-1] in "12345":
        return name[:-3]
    return name


def _bases_present(df, base_columns):
    """True only if every required base column has at least one matching column in df."""
    for b in base_columns:
        stem = _strip_slot_suffix(b)
        found = stem in df.columns or any(
            f"{stem}_s{k}" in df.columns for k in SLOTS
        )
        if not found:
            return False
    return True


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _mean_of_products(df, a_base, b_base, scale):
    parts = []
    for k in SLOTS:
        a = _slot(df, a_base, k)
        b = _slot(df, b_base, k)
        parts.append(a * b / scale)
    return pd.concat(parts, axis=1).mean(axis=1)


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Career peak fee to current value, log ratio (s1 only)
    name = "career_peak_fee_to_current_value_log_ratio"
    if _bases_present(df, ["tm_prior_max_fee_eur_s1", "mv_start_eur_s1"]):
        peak = _numeric_col(df, "tm_prior_max_fee_eur_s1")
        value = _numeric_col(df, "mv_start_eur_s1")
        peak_ok = peak.where(peak > 0)
        value_ok = value.where(value > 0)
        out[name] = np.log(peak_ok) - np.log(value_ok)
    else:
        out[name] = _nan_series(df)

    # 2. Box touch to shot conversion, mean over valid slots
    name = "box_touch_to_shot_conversion_mean"
    if _bases_present(df, ["Touches in box per 90", "Shots per 90"]):
        ratios = []
        for k in SLOTS:
            touches = _slot(df, "Touches in box per 90", k)
            shots = _slot(df, "Shots per 90", k)
            shots_ok = shots.where(shots > 0)
            ratios.append(touches / shots_ok)
        out[name] = pd.concat(ratios, axis=1).mean(axis=1)
    else:
        out[name] = _nan_series(df)

    # 3. Penalty duty share: observed penalties / observed matches
    name = "penalty_duty_share_observed"
    if _bases_present(df, ["Penalties taken", "matches"]):
        pen_sum = pd.Series(0.0, index=df.index)
        match_sum = pd.Series(0.0, index=df.index)
        for k in SLOTS:
            pen = _slot(df, "Penalties taken", k)
            mat = _slot(df, "matches", k)
            valid = pen.notna() & mat.notna() & (mat > 0)
            pen_sum = pen_sum + pen.where(valid, 0.0)
            match_sum = match_sum + mat.where(valid, 0.0)
        out[name] = (pen_sum / match_sum.where(match_sum > 0)).where(match_sum > 0)
    else:
        out[name] = _nan_series(df)

    # 4. Club tier shift vs history (positive = moved to stronger club)
    name = "club_tier_shift_vs_history"
    if _bases_present(df, ["club_tier"]):
        c1 = _slot(df, "club_tier", 1)
        hist_parts = [_slot(df, "club_tier", k) for k in (2, 3, 4, 5)]
        h = pd.concat(hist_parts, axis=1).mean(axis=1)
        out[name] = h - c1
    else:
        out[name] = _nan_series(df)

    # 5. Aerial duels won per 90, mean over observed slots
    name = "aerial_duels_won_per_90_mean"
    if _bases_present(df, ["Aerial duels per 90", "Aerial duels won, %"]):
        out[name] = _mean_of_products(
            df, "Aerial duels per 90", "Aerial duels won, %", 100.0
        )
    else:
        out[name] = _nan_series(df)

    # 6. Successful dribbles per 90, mean over observed slots
    name = "successful_dribbles_per_90_mean"
    if _bases_present(df, ["Dribbles per 90", "Successful dribbles, %"]):
        out[name] = _mean_of_products(
            df, "Dribbles per 90", "Successful dribbles, %", 100.0
        )
    else:
        out[name] = _nan_series(df)

    # 7. Defensive duels won per 90, mean over observed slots
    name = "defensive_duels_won_per_90_mean"
    if _bases_present(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        out[name] = _mean_of_products(
            df, "Defensive duels per 90", "Defensive duels won, %", 100.0
        )
    else:
        out[name] = _nan_series(df)

    # 8. Minutes-weighted successful attacking actions per 90
    name = "attacking_actions_per_90_minutes_weighted"
    if _bases_present(
        df, ["Successful attacking actions per 90", "minutes"]
    ):
        num_sum = pd.Series(0.0, index=df.index)
        min_sum = pd.Series(0.0, index=df.index)
        for k in SLOTS:
            act = _slot(df, "Successful attacking actions per 90", k)
            mins = _slot(df, "minutes", k)
            valid = act.notna() & mins.notna() & (mins > 0)
            num_sum = num_sum + (act * mins).where(valid, 0.0)
            min_sum = min_sum + mins.where(valid, 0.0)
        out[name] = (num_sum / min_sum.where(min_sum > 0)).where(min_sum > 0)
    else:
        out[name] = _nan_series(df)

    return out