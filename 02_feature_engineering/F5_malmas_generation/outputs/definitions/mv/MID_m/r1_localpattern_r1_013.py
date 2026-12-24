def _slot_matrix(df, prefix):
    n = len(df)
    out = np.full((n, 5), np.nan, dtype=float)
    for k in range(1, 6):
        col = f"{prefix}_s{k}"
        if col in df.columns:
            out[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _is_valid(v):
    return not np.isnan(v)


def _drawdown_from_peak_log(mv_row):
    s1 = mv_row[0]
    if not _is_valid(s1) or s1 <= 0:
        return np.nan
    positives = [v for v in mv_row if _is_valid(v) and v > 0]
    if not positives:
        return np.nan
    peak = max(positives)
    if peak <= 0:
        return np.nan
    return math.log(peak) - math.log(s1)


def _direction_reversals(mv_row):
    # Chronological order: oldest (s5) to most recent (s1)
    chain = [v for v in mv_row[::-1] if _is_valid(v) and v > 0]
    if len(chain) < 3:
        return np.nan
    logs = [math.log(v) for v in chain]
    diffs = [logs[i + 1] - logs[i] for i in range(len(logs) - 1)]
    count = 0
    for i in range(len(diffs) - 1):
        a, b = diffs[i], diffs[i + 1]
        if a != 0 and b != 0 and (a > 0) != (b > 0):
            count += 1
    return float(count)


def _key_pass_career_high_flag(kp_row):
    s1 = kp_row[0]
    priors = [v for v in kp_row[1:] if _is_valid(v)]
    if not _is_valid(s1) or not priors:
        return np.nan
    return 1.0 if s1 > max(priors) else 0.0


def _xg_recent_shock_z(xg_row):
    s1 = xg_row[0]
    priors = [v for v in xg_row[1:] if _is_valid(v)]
    if not _is_valid(s1) or len(priors) < 2:
        return np.nan
    m = sum(priors) / len(priors)
    var = sum((x - m) ** 2 for x in priors) / len(priors)
    sd = math.sqrt(var)
    if sd <= 0:
        return np.nan
    return (s1 - m) / sd


def _fringe_minutes_season_share(min_row):
    obs = [v for v in min_row if _is_valid(v)]
    if not obs:
        return np.nan
    return sum(1 for v in obs if v < 900) / len(obs)


def _zero_goal_season_share(goal_row):
    obs = [v for v in goal_row if _is_valid(v)]
    if not obs:
        return np.nan
    return sum(1 for v in obs if v == 0) / len(obs)


def _tier_change_count(tier_row):
    # Chronological order: oldest (s5) to most recent (s1)
    seq = [v for v in tier_row[::-1] if _is_valid(v)]
    if len(seq) < 2:
        return np.nan
    return float(sum(1 for i in range(len(seq) - 1) if seq[i] != seq[i + 1]))


def _mv_peak_recency(mv_row):
    best_idx = None
    best_val = None
    for i, v in enumerate(mv_row):
        if not _is_valid(v) or v <= 0:
            continue
        if best_val is None or v > best_val:  # strict > keeps smallest k on ties
            best_val = v
            best_idx = i
    if best_idx is None:
        return np.nan
    # k* = best_idx + 1, return k* - 1 = best_idx
    return float(best_idx)


def derive_features(df):
    n = len(df)
    mv = _slot_matrix(df, "mv_season_end_eur")
    club_tier = _slot_matrix(df, "club_tier")
    kp = _slot_matrix(df, "Key passes per 90")
    xg = _slot_matrix(df, "xG per 90")
    minutes = _slot_matrix(df, "minutes")
    goals = _slot_matrix(df, "Goals per 90")
    tier = _slot_matrix(df, "tier")

    out = {
        "mv_drawdown_from_peak_log": np.full(n, np.nan),
        "mv_direction_reversals": np.full(n, np.nan),
        "club_tier_move_s1_s2": np.full(n, np.nan),
        "key_pass_career_high_flag": np.full(n, np.nan),
        "xg_recent_shock_z": np.full(n, np.nan),
        "fringe_minutes_season_share": np.full(n, np.nan),
        "zero_goal_season_share": np.full(n, np.nan),
        "tier_change_count": np.full(n, np.nan),
        "mv_peak_recency": np.full(n, np.nan),
    }

    for i in range(n):
        out["mv_drawdown_from_peak_log"][i] = _drawdown_from_peak_log(mv[i])
        out["mv_direction_reversals"][i] = _direction_reversals(mv[i])

        s1_t, s2_t = club_tier[i][0], club_tier[i][1]
        if _is_valid(s1_t) and _is_valid(s2_t):
            out["club_tier_move_s1_s2"][i] = s2_t - s1_t

        out["key_pass_career_high_flag"][i] = _key_pass_career_high_flag(kp[i])
        out["xg_recent_shock_z"][i] = _xg_recent_shock_z(xg[i])
        out["fringe_minutes_season_share"][i] = _fringe_minutes_season_share(minutes[i])
        out["zero_goal_season_share"][i] = _zero_goal_season_share(goals[i])
        out["tier_change_count"][i] = _tier_change_count(tier[i])
        out["mv_peak_recency"][i] = _mv_peak_recency(mv[i])

    return pd.DataFrame(out, index=df.index)