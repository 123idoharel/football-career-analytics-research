def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, stem, slots, log_transform=False):
    cols = [_num(df, f"{stem}_s{k}").to_numpy(dtype=float) for k in slots]
    Y = np.column_stack(cols)
    if log_transform:
        Y_pos = np.where(Y > 0, Y, np.nan)
        Y = np.log(Y_pos)
    return Y


def _observed_slope(df, stem, slots, log_transform=False):
    Y = _slot_matrix(df, stem, slots, log_transform)
    t = np.array([-k for k in slots], dtype=float)
    M = ~np.isnan(Y)
    Yz = np.where(M, Y, 0.0)
    Tm = np.where(M, t[None, :], 0.0)
    n = M.sum(axis=1).astype(float)
    St = Tm.sum(axis=1)
    Sy = Yz.sum(axis=1)
    Stt = (Tm * Tm).sum(axis=1)
    Sty = (Tm * Yz).sum(axis=1)
    denom = n * Stt - St ** 2
    numer = n * Sty - St * Sy
    valid = (n >= 2) & (denom != 0)
    slope = np.full(len(n), np.nan)
    slope[valid] = numer[valid] / denom[valid]
    return pd.Series(slope, index=df.index, dtype=float)


def _observed_std(df, stem, slots):
    Y = _slot_matrix(df, stem, slots)
    M = ~np.isnan(Y)
    Yz = np.where(M, Y, 0.0)
    n = M.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, np.nan)
    mean = Yz.sum(axis=1) / n_safe
    mean_sq = (Yz ** 2).sum(axis=1) / n_safe
    var = mean_sq - mean ** 2
    var = np.where(var < 0, 0.0, var)
    std = np.sqrt(var)
    std = np.where(n >= 2, std, np.nan)
    return pd.Series(std, index=df.index, dtype=float)


def _feat_tier_adjusted_chance_creation(df):
    required = ["xA per 90_s1", "tier_s1"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _num(df, "xA per 90_s1") * _num(df, "tier_s1")


def _feat_xA_minus_key_pass_quality(df):
    required = ["xA per 90_s1", "Key passes per 90_s1"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    xa = _num(df, "xA per 90_s1")
    kp = _num(df, "Key passes per 90_s1")
    valid = kp > 0
    out = xa / (kp + 1e-6)
    return out.where(valid)


def _feat_successful_progressive_actions_per_90(df):
    required = ["Progressive passes per 90_s1", "Accurate progressive passes, %_s1", "Progressive runs per 90_s1"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    ppp = _num(df, "Progressive passes per 90_s1")
    acc = _num(df, "Accurate progressive passes, %_s1")
    prr = _num(df, "Progressive runs per 90_s1")
    return ppp * acc / 100.0 + prr


def _feat_xA_observed_slope(df):
    if "xA per 90" not in [c[:-3] for c in df.columns if c.endswith("_s1")] and not any(
        f"xA per 90_s{k}" in df.columns for k in range(1, 6)
    ):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _observed_slope(df, "xA per 90", [1, 2, 3, 4, 5])


def _feat_progressive_passes_observed_slope(df):
    if not any(f"Progressive passes per 90_s{k}" in df.columns for k in range(1, 6)):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _observed_slope(df, "Progressive passes per 90", [1, 2, 3, 4, 5])


def _feat_club_quality_step_up(df):
    required = ["club_tier_s1", "club_tier_s2"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _num(df, "club_tier_s2") - _num(df, "club_tier_s1")


def _feat_market_value_log_growth_observed(df):
    if not any(f"mv_start_eur_s{k}" in df.columns for k in range(1, 4)):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _observed_slope(df, "mv_start_eur", [1, 2, 3], log_transform=True)


def _feat_pass_completion_consistency(df):
    if not any(f"Accurate passes, %_s{k}" in df.columns for k in range(1, 6)):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _observed_std(df, "Accurate passes, %", [1, 2, 3, 4, 5])


def _feat_finishing_over_expectation(df):
    required = ["Goals per 90_s1", "xG per 90_s1"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    return _num(df, "Goals per 90_s1") - _num(df, "xG per 90_s1")


def _feat_successful_dribbles_per_90_times_duel_win(df):
    required = ["Dribbles per 90_s1", "Successful dribbles, %_s1", "Duels won, %_s1"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    d = _num(df, "Dribbles per 90_s1")
    sd = _num(df, "Successful dribbles, %_s1")
    dw = _num(df, "Duels won, %_s1")
    return d * (sd / 100.0) * (dw / 100.0)


def _feat_availability_minutes_share_observed(df):
    slots = [1, 2]
    if not any(f"minutes_s{k}" in df.columns and f"matches_s{k}" in df.columns for k in slots):
        return pd.Series(np.nan, index=df.index, dtype=float)
    total_min = np.zeros(len(df), dtype=float)
    total_matches = np.zeros(len(df), dtype=float)
    any_obs = np.zeros(len(df), dtype=bool)
    for k in slots:
        mins = _num(df, f"minutes_s{k}").to_numpy(dtype=float)
        mats = _num(df, f"matches_s{k}").to_numpy(dtype=float)
        both = ~np.isnan(mins) & ~np.isnan(mats)
        total_min += np.where(both, mins, 0.0)
        total_matches += np.where(both, mats, 0.0)
        any_obs |= both
    den = 90.0 * total_matches
    valid = any_obs & (den > 0)
    out = np.full(len(df), np.nan)
    out[valid] = total_min[valid] / den[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _feat_fee_to_valuation_premium(df):
    required = ["tm_prior_max_fee_eur_s1", "mv_start_eur_s1"]
    if not all(c in df.columns for c in required):
        return pd.Series(np.nan, index=df.index, dtype=float)
    fee = _num(df, "tm_prior_max_fee_eur_s1")
    mv = _num(df, "mv_start_eur_s1")
    valid = mv > 0
    return (fee / mv).where(valid)


def derive_features(df):
    features = {
        "tier_adjusted_chance_creation": _feat_tier_adjusted_chance_creation(df),
        "xA_minus_key_pass_quality": _feat_xA_minus_key_pass_quality(df),
        "successful_progressive_actions_per_90": _feat_successful_progressive_actions_per_90(df),
        "xA_observed_slope": _feat_xA_observed_slope(df),
        "Progressive_passes_observed_slope": _feat_progressive_passes_observed_slope(df),
        "club_quality_step_up": _feat_club_quality_step_up(df),
        "market_value_log_growth_observed": _feat_market_value_log_growth_observed(df),
        "pass_completion_consistency": _feat_pass_completion_consistency(df),
        "finishing_over_expectation": _feat_finishing_over_expectation(df),
        "successful_dribbles_per_90_times_duel_win": _feat_successful_dribbles_per_90_times_duel_win(df),
        "availability_minutes_share_observed": _feat_availability_minutes_share_observed(df),
        "fee_to_valuation_premium": _feat_fee_to_valuation_premium(df),
    }
    out = pd.DataFrame({name: pd.Series(s, index=df.index, dtype=float) for name, s in features.items()},
                       index=df.index)
    return out