def _get_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _weighted_mean(pairs, index):
    # pairs: list of (values Series, scalar weight)
    num = pd.Series(0.0, index=index)
    den = pd.Series(0.0, index=index)
    for v, w in pairs:
        m = v.notna()
        num = num + v.where(m, 0.0) * w
        den = den + m.astype(float) * w
    return (num / den).where(den > 0)


def _slot_name(prefix, k):
    return f"{prefix}_s{k}"


def engineer_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # 1. xg_against_recent_vs_history_change
    xg_prefix = "xG against per 90"
    s1_col = _slot_name(xg_prefix, 1)
    if _has_cols(df, [s1_col]):
        s1 = _get_series(df, s1_col)
        older = pd.concat(
            [_get_series(df, _slot_name(xg_prefix, k)) for k in range(2, 6)], axis=1
        )
        older_mean = older.mean(axis=1, skipna=True)
        older_count = older.notna().sum(axis=1)
        out["xg_against_recent_vs_history_change"] = (s1 - older_mean).where(
            s1.notna() & (older_count > 0)
        )
    else:
        out["xg_against_recent_vs_history_change"] = _nan_series(df)

    # 2. goals_conceded_above_xg_recency_weighted
    pairs = []
    for k in range(1, 6):
        gc = _get_series(df, _slot_name("Conceded goals per 90", k))
        xg = _get_series(df, _slot_name(xg_prefix, k))
        diff = gc - xg
        pairs.append((diff, 0.6 ** (k - 1)))
    out["goals_conceded_above_xg_recency_weighted"] = _weighted_mean(pairs, idx)

    # 3. pass_accuracy_slope_observed
    # Season index: s1 is most recent, so time index t = -k (higher = more recent)
    n = pd.Series(0.0, index=idx)
    sx = pd.Series(0.0, index=idx)
    sy = pd.Series(0.0, index=idx)
    sxy = pd.Series(0.0, index=idx)
    sxx = pd.Series(0.0, index=idx)
    for k in range(1, 6):
        v = _get_series(df, _slot_name("Accurate passes, %", k))
        m = v.notna().astype(float)
        t = -float(k)
        vz = v.where(v.notna(), 0.0)
        n = n + m
        sx = sx + m * t
        sy = sy + vz
        sxy = sxy + vz * t
        sxx = sxx + m * (t * t)
    denom = n * sxx - sx * sx
    valid = (n >= 2) & (denom.abs() > 0)
    safe_denom = denom.where(valid, 1.0)
    out["pass_accuracy_slope_observed"] = ((n * sxy - sx * sy) / safe_denom).where(valid)

    # 4. exits_per_shot_against_s1
    ex1 = _get_series(df, _slot_name("Exits per 90", 1))
    sh1 = _get_series(df, _slot_name("Shots against per 90", 1))
    valid = ex1.notna() & sh1.notna() & (sh1 > 0)
    safe_sh = sh1.where(valid, 1.0)
    out["exits_per_shot_against_s1"] = (ex1 / safe_sh).where(valid)

    # 5. minutes_per_appearance_recency_weighted
    pairs = []
    for k in range(1, 6):
        mins = _get_series(df, _slot_name("minutes", k))
        mats = _get_series(df, _slot_name("matches", k))
        valid = mins.notna() & mats.notna() & (mats > 0)
        ratio = (mins / mats.where(valid, 1.0)).where(valid)
        pairs.append((ratio, 0.6 ** (k - 1)))
    out["minutes_per_appearance_recency_weighted"] = _weighted_mean(pairs, idx)

    # 6. club_tier_move_change
    if _has_cols(df, ["club_tier_d", "club_tier_s1"]):
        d = _get_series(df, "club_tier_d")
        s1 = _get_series(df, "club_tier_s1")
        out["club_tier_move_change"] = (d - s1).where(d.notna() & s1.notna())
    else:
        out["club_tier_move_change"] = _nan_series(df)

    # 7. aerial_duels_won_volume_weighted_mean
    num = pd.Series(0.0, index=idx)
    den = pd.Series(0.0, index=idx)
    any_obs = pd.Series(False, index=idx)
    for k in range(1, 6):
        pct = _get_series(df, _slot_name("Aerial duels won, %", k))
        duels = _get_series(df, _slot_name("Aerial duels per 90", k))
        w = 0.6 ** (k - 1)
        m = pct.notna() & duels.notna()
        any_obs = any_obs | m
        num = num + (pct.where(m, 0.0) * duels.where(m, 0.0)) * w
        den = den + (duels.where(m, 0.0)) * w
    out["aerial_duels_won_volume_weighted_mean"] = (num / den.where(den != 0, np.nan)).where(
        any_obs & (den != 0)
    )

    # 8. exits_per_90_recency_weighted_mean
    pairs = []
    for k in range(1, 6):
        pairs.append((_get_series(df, _slot_name("Exits per 90", k)), 0.6 ** (k - 1)))
    out["exits_per_90_recency_weighted_mean"] = _weighted_mean(pairs, idx)

    return out[
        [
            "xg_against_recent_vs_history_change",
            "goals_conceded_above_xg_recency_weighted",
            "pass_accuracy_slope_observed",
            "exits_per_shot_against_s1",
            "minutes_per_appearance_recency_weighted",
            "club_tier_move_change",
            "aerial_duels_won_volume_weighted_mean",
            "exits_per_90_recency_weighted_mean",
        ]
    ]