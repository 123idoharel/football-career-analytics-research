SLOTS = [1, 2, 3, 4, 5]


def _slot_matrix(df, base, slots=SLOTS):
    """Return a DataFrame (rows x slots) of numeric values for a base column.
    Only observed slots are kept: NaN where the value is missing, and where an
    avail_<base>_s<k> flag exists it must be True. Returns None if no slot
    column for the base exists in df."""
    cols = []
    for k in slots:
        name = f"{base}_s{k}"
        if name not in df.columns:
            continue
        vals = pd.to_numeric(df[name], errors="coerce")
        avail_name = f"avail_{base}_s{k}"
        if avail_name in df.columns:
            avail = df[avail_name].fillna(False).astype(bool)
            vals = vals.where(avail)
        cols.append(vals.rename(k))
    if not cols:
        return None
    return pd.concat(cols, axis=1)


def _mean_observed(df, base):
    mat = _slot_matrix(df, base)
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return mat.mean(axis=1, skipna=True)


def _cv_observed(df, base, min_slots=2):
    mat = _slot_matrix(df, base)
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    count = mat.notna().sum(axis=1)
    mean = mat.mean(axis=1, skipna=True)
    std = mat.std(axis=1, ddof=0, skipna=True)
    cv = std / mean.replace(0, np.nan)
    return cv.where(count >= min_slots)


def _volume_s1(df, rate_base, pct_base):
    rate_col = f"{rate_base}_s1"
    pct_col = f"{pct_base}_s1"
    if rate_col not in df.columns or pct_col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    rate = pd.to_numeric(df[rate_col], errors="coerce")
    pct = pd.to_numeric(df[pct_col], errors="coerce")
    return rate * pct / 100.0


def build_derived_features(df):
    out = {}

    out["def_duel_won_cv_observed"] = _cv_observed(
        df, "Defensive duels won, %", min_slots=2
    )
    out["succ_def_actions_mean_observed"] = _mean_observed(
        df, "Successful defensive actions per 90"
    )
    out["shots_blocked_mean_observed"] = _mean_observed(
        df, "Shots blocked per 90"
    )
    out["progressive_completed_volume_s1"] = _volume_s1(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )
    out["long_pass_accuracy_mean_observed"] = _mean_observed(
        df, "Accurate long passes, %"
    )
    out["average_pass_length_mean_observed"] = _mean_observed(
        df, "Average pass length, m"
    )
    out["fouls_per_90_mean_observed"] = _mean_observed(
        df, "Fouls per 90"
    )
    out["aerial_duels_per90_mean_observed"] = _mean_observed(
        df, "Aerial duels per 90"
    )
    out["final_third_completed_volume_s1"] = _volume_s1(
        df, "Passes to final third per 90", "Accurate passes to final third, %"
    )
    out["yellow_cards_per_90_mean_observed"] = _mean_observed(
        df, "Yellow cards per 90"
    )

    result = pd.DataFrame(
        {k: pd.Series(v, index=df.index).astype("float64") for k, v in out.items()},
        index=df.index,
    )
    return result