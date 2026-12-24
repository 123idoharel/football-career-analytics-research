_FEATURE_NAMES = [
    "shot_weighted_save_rate_observed",
    "save_rate_recent_vs_career_s1",
    "prevented_goals_volatility_observed",
    "in_season_valuation_drift_s1",
    "moves_per_career_year_s1",
    "paid_move_share_s1",
    "forward_pass_orientation_s1",
    "short_vs_long_pass_accuracy_gap_s1",
    "injury_days_per_match_s1",
]


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _get_num(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _find_slots(df, base):
    slots = []
    prefix = base + "_s"
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                slots.append(int(suffix))
    return sorted(set(slots))


def _slot_frame(df, base, slots):
    cols = {}
    for k in slots:
        s = _get_num(df, f"{base}_s{k}")
        if s is not None:
            cols[k] = s
    if not cols:
        return None
    return pd.DataFrame(cols, index=df.index)


def _safe_ratio(num, den, valid):
    den_safe = den.where(valid & den.notna())
    return num / den_safe


def _shot_weighted_save_rate(df):
    base_names = ["Save rate, %", "Shots against per 90", "matches"]
    if not all(any(c.startswith(b + "_s") for c in df.columns if isinstance(c, str)) for b in base_names):
        return _nan_series(df.index)
    slots = sorted(set(_find_slots(df, "Save rate, %")) |
                   set(_find_slots(df, "Shots against per 90")) |
                   set(_find_slots(df, "matches")))
    if not slots:
        return _nan_series(df.index)

    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    for k in slots:
        sr = _get_num(df, f"Save rate, %_s{k}")
        sh = _get_num(df, f"Shots against per 90_s{k}")
        m = _get_num(df, f"matches_s{k}")
        if sr is None or sh is None or m is None:
            continue
        w = sh * m
        valid = sr.notna() & sh.notna() & m.notna() & (w > 0)
        num = num + (sr * w).where(valid, 0.0)
        den = den + w.where(valid, 0.0)
    result = num / den.where(den > 0)
    return result.where(den > 0)


def _save_rate_recent_vs_career(df):
    slots = _find_slots(df, "Save rate, %")
    s1 = _get_num(df, "Save rate, %_s1")
    frame = _slot_frame(df, "Save rate, %", slots)
    if s1 is None or frame is None:
        return _nan_series(df.index)
    count = frame.notna().sum(axis=1)
    career_mean = frame.mean(axis=1)
    valid = (count >= 2) & s1.notna()
    return (s1 - career_mean).where(valid)


def _prevented_goals_volatility(df):
    slots = _find_slots(df, "Prevented goals per 90")
    frame = _slot_frame(df, "Prevented goals per 90", slots)
    if frame is None:
        return _nan_series(df.index)
    count = frame.notna().sum(axis=1)
    mean = frame.mean(axis=1)
    std = frame.std(axis=1, ddof=0)
    abs_mean = mean.abs()
    valid = (count >= 2) & (abs_mean > 0)
    return (std / abs_mean.where(valid)).where(valid)


def _in_season_valuation_drift(df):
    end = _get_num(df, "mv_season_end_eur_s1")
    start = _get_num(df, "mv_season_start_eur_s1")
    if end is None or start is None:
        return _nan_series(df.index)
    pos = (end > 0) & (start > 0)
    return np.log(end.where(pos)) - np.log(start.where(pos))


def _moves_per_career_year(df):
    moves = _get_num(df, "tm_prior_move_count_s1")
    age = _get_num(df, "age_s1")
    if moves is None or age is None:
        return _nan_series(df.index)
    years = age - 16
    valid = moves.notna() & years.notna() & (years > 0)
    return _safe_ratio(moves, years, valid)


def _paid_move_share(df):
    paid = _get_num(df, "tm_prior_paid_transfer_count_s1")
    moves = _get_num(df, "tm_prior_move_count_s1")
    if paid is None or moves is None:
        return _nan_series(df.index)
    valid = paid.notna() & moves.notna() & (moves > 0)
    return _safe_ratio(paid, moves, valid)


def _forward_pass_orientation(df):
    fwd = _get_num(df, "Forward passes per 90_s1")
    passes = _get_num(df, "Passes per 90_s1")
    if fwd is None or passes is None:
        return _nan_series(df.index)
    valid = fwd.notna() & passes.notna() & (passes > 0)
    return _safe_ratio(fwd, passes, valid)


def _short_vs_long_gap(df):
    short = _get_num(df, "Accurate short / medium passes, %_s1")
    long_ = _get_num(df, "Accurate long passes, %_s1")
    if short is None or long_ is None:
        return _nan_series(df.index)
    return short - long_


def _injury_days_per_match(df):
    inj = _get_num(df, "inj_days_out_s1")
    matches = _get_num(df, "matches_s1")
    if inj is None or matches is None:
        return _nan_series(df.index)
    valid = inj.notna() & matches.notna() & (matches > 0)
    return _safe_ratio(inj, matches, valid)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["shot_weighted_save_rate_observed"] = _shot_weighted_save_rate(df)
    out["save_rate_recent_vs_career_s1"] = _save_rate_recent_vs_career(df)
    out["prevented_goals_volatility_observed"] = _prevented_goals_volatility(df)
    out["in_season_valuation_drift_s1"] = _in_season_valuation_drift(df)
    out["moves_per_career_year_s1"] = _moves_per_career_year(df)
    out["paid_move_share_s1"] = _paid_move_share(df)
    out["forward_pass_orientation_s1"] = _forward_pass_orientation(df)
    out["short_vs_long_pass_accuracy_gap_s1"] = _short_vs_long_gap(df)
    out["injury_days_per_match_s1"] = _injury_days_per_match(df)
    return out[_FEATURE_NAMES].astype(float)