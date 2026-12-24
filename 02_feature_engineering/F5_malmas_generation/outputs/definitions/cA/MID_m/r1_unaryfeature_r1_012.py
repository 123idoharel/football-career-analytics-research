def _slot_cols(df, base):
    """Return sorted list of (k, column_name) for columns named f'{base}_s{k}'."""
    prefix = base + "_s"
    out = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                out.append((int(suffix), c))
    return sorted(out)


def _numeric(df, col):
    """Return a numeric Series for col, or an all-NaN Series if absent."""
    if col is None or col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _resolve_base(df, candidates):
    """Return the first candidate that exists as a column or as slot columns."""
    for cand in candidates:
        if cand in df.columns or len(_slot_cols(df, cand)) > 0:
            return cand
    return None


def _observed_matrix(df, base):
    """Return DataFrame of numeric slot values (columns ordered by k), or None."""
    slots = _slot_cols(df, base)
    if slots:
        return pd.DataFrame(
            {c: pd.to_numeric(df[c], errors="coerce").astype("float64") for _, c in slots},
            index=df.index,
        ), [k for k, _ in slots]
    return None, []


def _row_mean_obs(df, candidates):
    base = _resolve_base(df, candidates)
    if base is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mat, _ = _observed_matrix(df, base)
    if mat is None:
        return _numeric(df, base)
    return mat.mean(axis=1, skipna=True)


def _row_std_obs(df, candidates, min_obs=2):
    base = _resolve_base(df, candidates)
    if base is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mat, _ = _observed_matrix(df, base)
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    counts = mat.notna().sum(axis=1)
    std = mat.std(axis=1, ddof=1, skipna=True)
    return std.where(counts >= min_obs)


def _defensive_slope(df, candidates):
    base = _resolve_base(df, candidates)
    result = np.full(len(df), np.nan, dtype="float64")
    if base is None:
        return pd.Series(result, index=df.index)
    mat, ks = _observed_matrix(df, base)
    if mat is None:
        return pd.Series(result, index=df.index)
    x_all = -np.asarray(ks, dtype="float64")
    values = mat.to_numpy(dtype="float64")
    for i in range(values.shape[0]):
        y = values[i]
        mask = ~np.isnan(y)
        if mask.sum() < 2:
            continue
        x = x_all[mask]
        if np.unique(x).size < 2:
            continue
        try:
            result[i] = np.polyfit(x, y[mask], 1)[0]
        except (np.linalg.LinAlgError, ValueError):
            result[i] = np.nan
    return pd.Series(result, index=df.index)


def _tier_change_oldest_to_s1(df, base="tier"):
    slots = _slot_cols(df, base)
    s1_col = None
    for k, c in slots:
        if k == 1:
            s1_col = c
    if s1_col is None:
        s1_col = base + "_s1" if (base + "_s1") in df.columns else None
    if s1_col is None or not slots:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mat = pd.DataFrame(
        {c: pd.to_numeric(df[c], errors="coerce").astype("float64") for _, c in slots},
        index=df.index,
    )
    ks = [k for k, _ in slots]
    cols = [c for _, c in slots]
    counts = mat.notna().sum(axis=1)
    oldest = pd.Series(np.nan, index=df.index, dtype="float64")
    # Walk from oldest (largest k) to newest, keeping the first observed value.
    for k, c in sorted(slots, reverse=True):
        vals = mat[c]
        oldest = oldest.where(oldest.notna(), vals)
    s1_vals = _numeric(df, s1_col)
    change = s1_vals - oldest
    return change.where((counts >= 2) & s1_vals.notna() & oldest.notna())


def _safe_ratio(num, den, den_zero_null=True):
    num = pd.to_numeric(num, errors="coerce").astype("float64")
    den = pd.to_numeric(den, errors="coerce").astype("float64")
    if den_zero_null:
        den = den.where(den != 0)
    return num / den


def _log_change(start, end):
    start = pd.to_numeric(start, errors="coerce").astype("float64")
    end = pd.to_numeric(end, errors="coerce").astype("float64")
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    out = pd.Series(np.nan, index=start.index, dtype="float64")
    if valid.any():
        ratio = end[valid].to_numpy() / start[valid].to_numpy()
        out.loc[valid] = np.log(ratio)
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Defensive duel win rate trend slope
    out["defensive_duel_win_rate_trend_slope"] = _defensive_slope(
        df, ["Defensive duels won, %"]
    )

    # 2. Injury days out fraction (mean over observed slots / 365)
    inj_mean = _row_mean_obs(df, ["inj_days_out", "Injury days out"])
    out["injury_days_out_fraction_mean_obs"] = inj_mean / 365.0

    # 3. League tier change from oldest observed slot to s1
    out["league_tier_change_oldest_to_s1"] = _tier_change_oldest_to_s1(df, "tier")

    # 4. Career moves per year of age at cutoff
    moves = _numeric(df, "tm_prior_move_count_s1")
    age = _numeric(df, "age_s1")
    out["career_moves_per_year_s1"] = (moves / age).where(age.notna() & (age > 0))

    # 5. Offensive duel win rate mean over observed seasons
    out["offensive_duel_win_rate_mean_obs"] = _row_mean_obs(
        df, ["Offensive duels won, %"]
    )

    # 6. Share of prior moves that were paid transfers
    paid = _numeric(df, "tm_prior_paid_transfer_count_s1")
    total = _numeric(df, "tm_prior_move_count_s1")
    out["paid_transfer_share_s1"] = _safe_ratio(paid, total, den_zero_null=True)

    # 7. Pass accuracy volatility (sample std over observed values)
    out["pass_accuracy_volatility_obs"] = _row_std_obs(
        df, ["Accurate passes, %"], min_obs=2
    )

    # 8. In-season market value log change
    out["in_season_market_value_log_change_s1"] = _log_change(
        _numeric(df, "mv_start_eur_s1"), _numeric(df, "mv_end_eur_s1")
    )

    # 9. Fouls drawn to committed ratio in s1
    drawn = _numeric(df, "Fouls suffered per 90_s1")
    committed = _numeric(df, "Fouls per 90_s1")
    out["fouls_drawn_to_committed_ratio_s1"] = _safe_ratio(
        drawn, committed, den_zero_null=True
    )

    return out