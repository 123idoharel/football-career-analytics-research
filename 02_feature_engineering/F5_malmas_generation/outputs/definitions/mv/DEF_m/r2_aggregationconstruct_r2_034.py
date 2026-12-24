def _slot_ids(df, base):
    prefix = base + "_s"
    ids = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                ids.append(int(suffix))
    return sorted(set(ids))


def _union_ids(df, bases):
    ids = set()
    for b in bases:
        ids.update(_slot_ids(df, b))
    return sorted(ids)


def _slot_frame(df, base, ids):
    data = {}
    for k in ids:
        col = f"{base}_s{k}"
        if col in df.columns:
            data[k] = pd.to_numeric(df[col], errors="coerce").astype(float)
        else:
            data[k] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(data, index=df.index, columns=ids, dtype=float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _bases_present(df, bases):
    return all(len(_slot_ids(df, b)) > 0 for b in bases)


def _single_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return _nan_series(df)


def _tier_weighted_aerial_win_volume_mean(df):
    bases = ["Aerial duels per 90", "Aerial duels won, %", "tier"]
    if not _bases_present(df, bases):
        return _nan_series(df)
    ids = _union_ids(df, bases)
    if not ids:
        return _nan_series(df)
    p90 = _slot_frame(df, "Aerial duels per 90", ids)
    won = _slot_frame(df, "Aerial duels won, %", ids)
    tier = _slot_frame(df, "tier", ids)
    terms = p90 * won / 100.0 * (9.0 - tier)
    return terms.mean(axis=1, skipna=True)


def _career_age_span_observed(df):
    if not _bases_present(df, ["age"]) or "age_s1" not in df.columns:
        return _nan_series(df)
    ids = _slot_ids(df, "age")
    ages = _slot_frame(df, "age", ids)
    count = ages.notna().sum(axis=1)
    oldest_observed = ages.ffill(axis=1).iloc[:, -1]
    age_s1 = ages[1] if 1 in ids else _nan_series(df)
    span = age_s1 - oldest_observed
    return span.where(count >= 2)


def _tier_weighted_defensive_workload_mean(df):
    bases = ["Defensive duels per 90", "tier"]
    if not _bases_present(df, bases):
        return _nan_series(df)
    ids = _union_ids(df, bases)
    if not ids:
        return _nan_series(df)
    dd = _slot_frame(df, "Defensive duels per 90", ids)
    tier = _slot_frame(df, "tier", ids)
    terms = dd * (9.0 - tier)
    return terms.mean(axis=1, skipna=True)


def _interceptions_per_defensive_duel_mean(df):
    bases = ["Interceptions per 90", "Defensive duels per 90"]
    if not _bases_present(df, bases):
        return _nan_series(df)
    ids = _union_ids(df, bases)
    if not ids:
        return _nan_series(df)
    inter = _slot_frame(df, "Interceptions per 90", ids)
    dd = _slot_frame(df, "Defensive duels per 90", ids)
    ratio = inter / dd.replace(0, np.nan)
    return ratio.mean(axis=1, skipna=True)


def _slope_over_slots(df, base):
    ids = _slot_ids(df, base)
    if not ids:
        return _nan_series(df)
    Y = _slot_frame(df, base, ids).to_numpy(dtype=float)
    x = -np.array(ids, dtype=float)
    W = ~np.isnan(Y)
    bad = np.isinf(Y).any(axis=1)
    Yz = np.where(W, Y, 0.0)
    Wf = W.astype(float)
    n = Wf.sum(axis=1)
    sx = (Wf * x).sum(axis=1)
    sy = Yz.sum(axis=1)
    sxx = (Wf * x * x).sum(axis=1)
    sxy = (Yz * x).sum(axis=1)
    denom = n * sxx - sx * sx
    with np.errstate(divide="ignore", invalid="ignore"):
        slope = (n * sxy - sx * sy) / denom
    valid = (n >= 2) & (denom > 0) & (~bad)
    slope = np.where(valid, slope, np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _shots_blocked_per90_trend_slope(df):
    return _slope_over_slots(df, "Shots blocked per 90")


def _pass_completion_trend_slope(df):
    return _slope_over_slots(df, "Accurate passes, %")


def _offensive_duels_won_per90_mean(df):
    bases = ["Offensive duels per 90", "Offensive duels won, %"]
    if not _bases_present(df, bases):
        return _nan_series(df)
    ids = _union_ids(df, bases)
    if not ids:
        return _nan_series(df)
    off = _slot_frame(df, "Offensive duels per 90", ids)
    won = _slot_frame(df, "Offensive duels won, %", ids)
    terms = off * won / 100.0
    return terms.mean(axis=1, skipna=True)


def _overall_duel_win_instability_std(df):
    if not _bases_present(df, ["Duels won, %"]):
        return _nan_series(df)
    ids = _slot_ids(df, "Duels won, %")
    won = _slot_frame(df, "Duels won, %", ids)
    count = won.notna().sum(axis=1)
    std = won.std(axis=1, ddof=0, skipna=True)
    return std.where(count >= 2)


def _injury_days_recent_minus_history(df):
    if "inj_days_out_s1" not in df.columns:
        return _nan_series(df)
    ids = _slot_ids(df, "inj_days_out")
    s1 = _single_col(df, "inj_days_out_s1")
    if not ids:
        return _nan_series(df)
    hist = _slot_frame(df, "inj_days_out", ids).mean(axis=1, skipna=True)
    return s1 - hist


def _paid_transfer_share_of_career_moves_s1(df):
    paid = _single_col(df, "tm_prior_paid_transfer_count_s1")
    moves = _single_col(df, "tm_prior_move_count_s1")
    return paid / moves.replace(0, np.nan)


def _long_pass_share_of_passing_mean(df):
    bases = ["Long passes per 90", "Passes per 90"]
    if not _bases_present(df, bases):
        return _nan_series(df)
    ids = _union_ids(df, bases)
    if not ids:
        return _nan_series(df)
    long_p = _slot_frame(df, "Long passes per 90", ids)
    passes = _slot_frame(df, "Passes per 90", ids)
    ratio = long_p / passes.replace(0, np.nan)
    return ratio.mean(axis=1, skipna=True)


def build_derived_features(df):
    features = {
        "tier_weighted_aerial_win_volume_mean": _tier_weighted_aerial_win_volume_mean(df),
        "career_age_span_observed": _career_age_span_observed(df),
        "tier_weighted_defensive_workload_mean": _tier_weighted_defensive_workload_mean(df),
        "interceptions_per_defensive_duel_mean": _interceptions_per_defensive_duel_mean(df),
        "shots_blocked_per90_trend_slope": _shots_blocked_per90_trend_slope(df),
        "pass_completion_trend_slope": _pass_completion_trend_slope(df),
        "offensive_duels_won_per90_mean": _offensive_duels_won_per90_mean(df),
        "overall_duel_win_instability_std": _overall_duel_win_instability_std(df),
        "injury_days_recent_minus_history": _injury_days_recent_minus_history(df),
        "paid_transfer_share_of_career_moves_s1": _paid_transfer_share_of_career_moves_s1(df),
        "long_pass_share_of_passing_mean": _long_pass_share_of_passing_mean(df),
    }
    out = pd.DataFrame(
        {name: pd.Series(values, index=df.index, dtype=float) for name, values in features.items()},
        index=df.index,
    )
    return out