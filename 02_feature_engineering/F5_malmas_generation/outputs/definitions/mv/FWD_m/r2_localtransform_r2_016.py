def _get_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_matrix(df, cols):
    mat = np.column_stack([_get_series(df, c).to_numpy() for c in cols]) if cols else np.empty((len(df), 0))
    return mat.astype(float)


def _cv_observed(df, cols, min_slots=2):
    X = _get_matrix(df, cols)
    mask = ~np.isnan(X)
    Xf = np.where(mask, X, 0.0)
    n = mask.sum(axis=1)
    safe_n = np.where(n > 0, n, 1)
    mean = Xf.sum(axis=1) / safe_n
    dev = np.where(mask, X - mean[:, None], 0.0)
    ssd = (dev ** 2).sum(axis=1)
    safe_nm1 = np.where(n > 1, n - 1, 1)
    std = np.sqrt(ssd / safe_nm1)
    valid = (n >= min_slots) & (mean != 0)
    out = np.where(valid, std / np.where(mean != 0, mean, 1.0), np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def _slope_observed(df, cols, min_slots=2):
    X = _get_matrix(df, cols)
    mask = ~np.isnan(X)
    Xf = np.where(mask, X, 0.0)
    k = np.arange(1, len(cols) + 1, dtype=float)
    x = -k
    n = mask.sum(axis=1).astype(float)
    sx = (mask * x).sum(axis=1)
    sy = Xf.sum(axis=1)
    sxy = (Xf * x).sum(axis=1)
    sxx = (mask * (x ** 2)).sum(axis=1)
    denom = n * sxx - sx ** 2
    valid = (n >= min_slots) & (denom != 0)
    slope = np.where(valid, (n * sxy - sx * sy) / np.where(valid, denom, 1.0), np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _duel_weighted_win_rate(df, won_cols, duel_cols):
    W = _get_matrix(df, won_cols)
    D = _get_matrix(df, duel_cols)
    both = (~np.isnan(W)) & (~np.isnan(D))
    Wf = np.where(both, W, 0.0)
    Df = np.where(both, D, 0.0)
    num = (Wf * Df).sum(axis=1)
    den = Df.sum(axis=1)
    n_obs = both.sum(axis=1)
    valid = (n_obs > 0) & (den != 0)
    out = np.where(valid, num / np.where(den != 0, den, 1.0), np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def _safe_divide(num, den):
    den = den.where(den != 0)
    return num / den


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)

    # 1. Minutes consistency (CV over observed seasons)
    minutes_cols = [f"minutes_s{k}" for k in range(1, 6)]
    result["minutes_consistency_cv_observed"] = _cv_observed(df, minutes_cols, min_slots=2)

    # 2. Shot volume trend slope
    shot_cols = [f"Shots per 90_s{k}" for k in range(1, 6)]
    result["shot_volume_trend_slope_observed"] = _slope_observed(df, shot_cols, min_slots=2)

    # 3. Successful progressive passes per 90 (most recent season)
    ppp = _get_series(df, "Progressive passes per 90_s1")
    acc = _get_series(df, "Accurate progressive passes, %_s1")
    result["successful_progressive_passes_per_90_s1"] = ppp * acc / 100.0

    # 4. Box touch trend slope
    box_cols = [f"Touches in box per 90_s{k}" for k in range(1, 6)]
    result["box_touch_trend_slope_observed"] = _slope_observed(df, box_cols, min_slots=2)

    # 5. Fouls drawn to committed ratio (most recent season)
    drawn = _get_series(df, "Fouls suffered per 90_s1")
    committed = _get_series(df, "Fouls per 90_s1")
    result["fouls_drawn_to_committed_ratio_s1"] = _safe_divide(drawn, committed)

    # 6. Career moves per year of age
    moves = _get_series(df, "tm_prior_move_count_s1")
    age = _get_series(df, "age_s1")
    result["career_moves_per_year_s1"] = _safe_divide(moves, age)

    # 7. Availability share over a 365-day window
    inj = _get_series(df, "inj_days_out_s1")
    result["availability_share_s1"] = 1.0 - inj.clip(upper=365.0) / 365.0

    # 8. Club tier step (s2 to s1)
    tier_s1 = _get_series(df, "club_tier_s1")
    tier_s2 = _get_series(df, "club_tier_s2")
    result["club_tier_step_up_s2_to_s1"] = tier_s2 - tier_s1

    # 9. Duel volume-weighted win rate across observed seasons
    won_cols = [f"Duels won, %_s{k}" for k in range(1, 6)]
    duel_cols = [f"Duels per 90_s{k}" for k in range(1, 6)]
    result["duel_volume_weighted_win_rate_observed"] = _duel_weighted_win_rate(df, won_cols, duel_cols)

    return result