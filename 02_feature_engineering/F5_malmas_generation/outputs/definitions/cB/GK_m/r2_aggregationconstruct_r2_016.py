def _slot_names(base):
    return [f"{base}_s{k}" for k in range(1, 6)]


def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _base_present(df, base):
    return any(c in df.columns for c in _slot_names(base))


def _slot_matrix(df, base):
    return np.column_stack(
        [_numeric_col(df, c).to_numpy() for c in _slot_names(base)]
    ).reshape(len(df), 5)


def _pooled_ratio(df, num_base, den_base):
    n = len(df)
    if not (_base_present(df, num_base) and _base_present(df, den_base)):
        return pd.Series(np.nan, index=df.index, dtype=float)
    num_sum = np.zeros(n)
    den_sum = np.zeros(n)
    pair_count = np.zeros(n)
    for num_col, den_col in zip(_slot_names(num_base), _slot_names(den_base)):
        a = _numeric_col(df, num_col).to_numpy()
        b = _numeric_col(df, den_col).to_numpy()
        both = ~np.isnan(a) & ~np.isnan(b)
        num_sum += np.where(both, a, 0.0)
        den_sum += np.where(both, b, 0.0)
        pair_count += both
    out = np.full(n, np.nan)
    valid = (pair_count >= 1) & (den_sum > 0)
    out[valid] = num_sum[valid] / den_sum[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _slot_slope(df, base):
    n = len(df)
    if not _base_present(df, base):
        return pd.Series(np.nan, index=df.index, dtype=float)
    Y = _slot_matrix(df, base)
    t = np.array([5.0, 4.0, 3.0, 2.0, 1.0])  # t = 6 - k for k = 1..5
    mask = ~np.isnan(Y)
    m = mask.astype(float)
    Y0 = np.where(mask, Y, 0.0)
    cnt = m.sum(axis=1)
    sx = (m * t).sum(axis=1)
    sy = Y0.sum(axis=1)
    sxx = (m * t * t).sum(axis=1)
    sxy = (Y0 * t).sum(axis=1)
    denom = cnt * sxx - sx ** 2
    valid = (cnt >= 2) & (denom > 0)
    out = np.full(n, np.nan)
    out[valid] = (cnt * sxy - sx * sy)[valid] / denom[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _injury_mean(df):
    if not _base_present(df, "inj_count"):
        return pd.Series(np.nan, index=df.index, dtype=float)
    mat = pd.DataFrame(_slot_matrix(df, "inj_count"), index=df.index)
    return mat.mean(axis=1, skipna=True).astype(float)


def _moves_per_age(df):
    moves = _numeric_col(df, "tm_prior_move_count_s1")
    age = _numeric_col(df, "age_s1")
    age_safe = age.where(age > 0)
    return (moves / age_safe).astype(float)


def _fee_ratio(df):
    last_fee = _numeric_col(df, "tm_prior_last_paid_fee_eur_s1")
    max_fee = _numeric_col(df, "tm_prior_max_fee_eur_s1")
    max_safe = max_fee.where(max_fee > 0)
    return (last_fee / max_safe).astype(float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["conceded_per_shot_faced_pooled_obs"] = _pooled_ratio(
        df, "Conceded goals per 90", "Shots against per 90"
    )
    out["vertical_pass_share_of_passes_obs"] = _pooled_ratio(
        df, "Vertical passes per 90", "Passes per 90"
    )
    out["aerial_contest_volume_slope_obs"] = _slot_slope(
        df, "Aerial duels per 90"
    )
    out["exit_activity_slope_obs"] = _slot_slope(df, "Exits per 90")
    out["injury_spell_count_mean_obs"] = _injury_mean(df)
    out["moves_per_age_year_s1"] = _moves_per_age(df)
    out["latest_paid_fee_to_peak_fee_ratio_s1"] = _fee_ratio(df)

    return out