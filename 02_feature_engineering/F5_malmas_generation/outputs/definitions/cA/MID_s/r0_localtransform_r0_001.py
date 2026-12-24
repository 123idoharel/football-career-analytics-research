def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: {col}")
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den):
    den = den.where(den != 0)
    out = num / den
    return out.replace([np.inf, -np.inf], np.nan)


def compute_log_market_value_growth(df):
    start = _safe_col(df, "mv_start_eur")
    end = _safe_col(df, "mv_end_eur")
    valid = (start > 0) & (end > 0)
    ratio = (end / start).where(valid)
    return np.log(ratio)


def compute_goals_minus_xg_per_90(df):
    goals = _safe_col(df, "Goals per 90")
    xg = _safe_col(df, "xG per 90")
    return goals - xg


def compute_xa_per_key_pass(df):
    xa = _safe_col(df, "xA per 90")
    kp = _safe_col(df, "Key passes per 90")
    return _safe_ratio(xa, kp.where(kp > 0))


def compute_key_pass_share_of_box_entries(df):
    kp = _safe_col(df, "Key passes per 90")
    pen = _safe_col(df, "Passes to penalty area per 90")
    return _safe_ratio(kp, pen.where(pen > 0))


def compute_progression_by_carry_share(df):
    runs = _safe_col(df, "Progressive runs per 90")
    passes = _safe_col(df, "Progressive passes per 90")
    total = runs + passes
    return _safe_ratio(runs, total.where(total != 0))


def compute_minutes_per_appearance(df):
    minutes = _safe_col(df, "minutes")
    matches = _safe_col(df, "matches")
    return _safe_ratio(minutes, matches.where(matches > 0))


def compute_log_injury_days_out(df):
    days = _safe_col(df, "inj_days_out")
    return np.log1p(days.where(days >= 0))


def compute_competitive_level_rank(df):
    tier = _safe_col(df, "tier")
    club_tier = _safe_col(df, "club_tier")
    return (tier - 1) * 4 + club_tier


def compute_elite_acceleration_flag(df):
    acc = _safe_col(df, "Accelerations per 90")
    flag = (acc >= 1.774).astype("float")
    return flag.where(acc.notna())


def compute_features(df):
    """Entry point: derive all features and return them as a DataFrame."""
    result = pd.DataFrame(index=df.index)
    result["log_market_value_growth"] = compute_log_market_value_growth(df)
    result["goals_minus_xg_per_90"] = compute_goals_minus_xg_per_90(df)
    result["xa_per_key_pass"] = compute_xa_per_key_pass(df)
    result["key_pass_share_of_box_entries"] = compute_key_pass_share_of_box_entries(df)
    result["progression_by_carry_share"] = compute_progression_by_carry_share(df)
    result["minutes_per_appearance"] = compute_minutes_per_appearance(df)
    result["log_injury_days_out"] = compute_log_injury_days_out(df)
    result["competitive_level_rank"] = compute_competitive_level_rank(df)
    result["elite_acceleration_flag"] = compute_elite_acceleration_flag(df)
    return result