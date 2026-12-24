def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, stem, n_slots=5):
    cols = [_numeric_col(df, f"{stem}_s{k}").to_numpy() for k in range(1, n_slots + 1)]
    return np.column_stack(cols).astype(float)


def _safe_ratio(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    valid = np.isfinite(num) & np.isfinite(den) & (den != 0)
    out = np.full(num.shape, np.nan, dtype=float)
    np.divide(num, den, out=out, where=valid)
    return out


def _slot_mean(Y):
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1)
    total = np.where(M, Y, 0.0).sum(axis=1)
    safe_cnt = np.where(cnt > 0, cnt, 1)
    return np.where(cnt > 0, total / safe_cnt, np.nan)


def _slot_slope(Y, n_slots=5):
    # Time index: s1 (most recent) -> -1, ..., s5 (oldest) -> -5.
    # A positive slope therefore means the metric rises over recent time.
    x = -np.arange(1, n_slots + 1, dtype=float)
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    Y0 = np.where(M, Y, 0.0)
    n = Mf.sum(axis=1)
    sx = (Mf * x).sum(axis=1)
    sy = Y0.sum(axis=1)
    sxx = (Mf * x * x).sum(axis=1)
    sxy = (Y0 * x).sum(axis=1)
    denom = n * sxx - sx * sx
    valid = (n >= 2) & (denom > 0)
    safe_denom = np.where(valid, denom, 1.0)
    slope = (n * sxy - sx * sy) / safe_denom
    return np.where(valid, slope, np.nan)


def compute_derived_features(df):
    out = {}

    # progression_rate_s1
    prog_s1 = _numeric_col(df, "Progressive passes per 90_s1").to_numpy()
    passes_s1 = _numeric_col(df, "Passes per 90_s1").to_numpy()
    out["progression_rate_s1"] = _safe_ratio(prog_s1, passes_s1)

    # progressive_pass_trend
    prog_slots = _slot_matrix(df, "Progressive passes per 90")
    out["progressive_pass_trend"] = _slot_slope(prog_slots)

    # defensive_reading_ability_mean
    intercept_slots = _slot_matrix(df, "Interceptions per 90")
    out["defensive_reading_ability_mean"] = _slot_mean(intercept_slots)

    # minutes_per_appearance_s1
    minutes_s1 = _numeric_col(df, "minutes_s1").to_numpy()
    matches_s1 = _numeric_col(df, "matches_s1").to_numpy()
    out["minutes_per_appearance_s1"] = _safe_ratio(minutes_s1, matches_s1 * 90.0)

    # injury_days_out_mean
    inj_slots = _slot_matrix(df, "inj_days_out")
    out["injury_days_out_mean"] = _slot_mean(inj_slots)

    # division_tier_step
    tier_d = _numeric_col(df, "tier_d").to_numpy()
    tier_s1 = _numeric_col(df, "tier_s1").to_numpy()
    out["division_tier_step"] = np.where(
        np.isfinite(tier_s1) & np.isfinite(tier_d), tier_d - tier_s1, np.nan
    )

    # club_standing_step
    club_d = _numeric_col(df, "club_tier_d").to_numpy()
    club_s1 = _numeric_col(df, "club_tier_s1").to_numpy()
    out["club_standing_step"] = np.where(
        np.isfinite(club_s1) & np.isfinite(club_d), club_d - club_s1, np.nan
    )

    # finishing_over_expectation_s1
    goals_s1 = _numeric_col(df, "Goals per 90_s1").to_numpy()
    xg_s1 = _numeric_col(df, "xG per 90_s1").to_numpy()
    out["finishing_over_expectation_s1"] = np.where(
        np.isfinite(goals_s1) & np.isfinite(xg_s1), goals_s1 - xg_s1, np.nan
    )

    # defensive_duel_success_mean
    duel_slots = _slot_matrix(df, "Defensive duels won, %")
    out["defensive_duel_success_mean"] = _slot_mean(duel_slots)

    # market_value_momentum
    mv_pre = _numeric_col(df, "mv_pre_transfer_eur").to_numpy()
    mv_start = _numeric_col(df, "mv_season_start_eur_s1").to_numpy()
    out["market_value_momentum"] = _safe_ratio(mv_pre, mv_start)

    return pd.DataFrame(out, index=df.index)