SLOTS = [1, 2, 3, 4, 5]
SPIKE_Z_THRESHOLD = 1.5
SLIDING_TACKLE_THRESHOLD = 1.39

DEF_ACTIONS_STEM = "Successful defensive actions per 90"
DUEL_WIN_STEM = "Defensive duels won, %"
PROG_PASSES_STEM = "Progressive passes per 90"


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _single_column(df, name):
    if name not in df.columns:
        return _nan_series(df)
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _slot_matrix(df, stem):
    data = {}
    for k in SLOTS:
        data[k] = _single_column(df, f"{stem}_s{k}")
    return pd.DataFrame(data, index=df.index, dtype=float)


def _own_history_z(matrix):
    s1 = matrix[1]
    mean_obs = matrix.mean(axis=1)
    std_obs = matrix.std(axis=1, ddof=1)
    std_safe = std_obs.where(std_obs > 0)
    return (s1 - mean_obs) / std_safe


def _duel_trend_slope(matrix):
    mask = matrix.notna().values.astype(float)
    vals = matrix.fillna(0.0).values
    x = np.array([6 - k for k in SLOTS], dtype=float)  # most recent (s1) gets largest x

    n = mask.sum(axis=1)
    sx = (mask * x).sum(axis=1)
    sy = (mask * vals).sum(axis=1)
    sxx = (mask * (x ** 2)).sum(axis=1)
    sxy = (mask * x * vals).sum(axis=1)

    den = n * sxx - sx ** 2
    valid = (n >= 2) & (den > 0)
    den_safe = np.where(valid, den, 1.0)
    num = n * sxy - sx * sy
    slope = np.where(valid, num / den_safe, np.nan)
    return pd.Series(slope, index=matrix.index, dtype=float)


def _coefficient_of_variation(matrix):
    count = matrix.notna().sum(axis=1)
    mean = matrix.mean(axis=1)
    std = matrix.std(axis=1, ddof=1)
    mean_safe = mean.where(mean != 0)
    cv = std / mean_safe
    return cv.where(count >= 2)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # Defensive actions: own-history spike z-score and flag
    def_matrix = _slot_matrix(df, DEF_ACTIONS_STEM)
    spike_z = _own_history_z(def_matrix)
    out["def_actions_own_history_spike_z"] = spike_z
    out["def_actions_own_history_spike_flag"] = (
        (spike_z > SPIKE_Z_THRESHOLD).astype(float).where(spike_z.notna())
    )

    # Defensive duels won, %: trend slope and coefficient of variation
    duel_matrix = _slot_matrix(df, DUEL_WIN_STEM)
    out["duel_win_trend_slope"] = _duel_trend_slope(duel_matrix)
    out["duel_win_cv_consistency"] = _coefficient_of_variation(duel_matrix)

    # Aerial wins per 90
    aerial_per90 = _single_column(df, "Aerial duels per 90_s1")
    aerial_won_pct = _single_column(df, "Aerial duels won, %_s1")
    out["aerial_wins_per_90_s1"] = aerial_per90 * (aerial_won_pct / 100.0)

    # Sliding tackles upper tail flag
    sliding = _single_column(df, "PAdj Sliding tackles_s1")
    out["sliding_tackle_upper_tail_flag"] = (
        (sliding > SLIDING_TACKLE_THRESHOLD).astype(float).where(sliding.notna())
    )

    # Minutes per appearance
    minutes = _single_column(df, "minutes_s1")
    matches = _single_column(df, "matches_s1")
    out["minutes_per_appearance_s1"] = minutes / matches.where(matches > 0)

    # Tier step (tier_s2 - tier_s1)
    tier_s1 = _single_column(df, "tier_s1")
    tier_s2 = _single_column(df, "tier_s2")
    out["tier_step_s2_to_s1"] = tier_s2 - tier_s1

    # Progressive passes own-history spike z-score
    prog_matrix = _slot_matrix(df, PROG_PASSES_STEM)
    out["prog_passes_own_history_spike_z"] = _own_history_z(prog_matrix)

    return out