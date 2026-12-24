def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has(df, cols):
    return all(c in df.columns for c in cols)


def _market_value_rank(df):
    if not _has(df, ["mv_end_eur_s1"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mv = _num(df, "mv_end_eur_s1")
    log_mv = pd.Series(np.nan, index=df.index, dtype="float64")
    pos = mv > 0
    log_mv.loc[pos] = np.log(mv.loc[pos])
    return log_mv.rank(pct=True)


def _paid_share(df):
    if not _has(df, ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    paid = _num(df, "tm_prior_paid_transfer_count_s1")
    moves = _num(df, "tm_prior_move_count_s1")
    return paid / moves.where(moves != 0)


def _moves_per_career_year(df):
    if not _has(df, ["tm_prior_move_count_s1", "age_s1"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    moves = _num(df, "tm_prior_move_count_s1")
    years = (_num(df, "age_s1") - 16)
    return moves / years.where(years > 0)


def _aerial_mean(df):
    products = []
    for k in range(1, 6):
        vol_col = "Aerial duels per 90_s" + str(k)
        pct_col = "Aerial duels won, %_s" + str(k)
        if _has(df, [vol_col, pct_col]):
            products.append(_num(df, vol_col) * _num(df, pct_col) / 100.0)
    if not products:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.concat(products, axis=1).mean(axis=1, skipna=True)


def _prevented_dispersion(df):
    cols = ["Prevented goals per 90_s" + str(k) for k in range(1, 6)]
    present = [c for c in cols if c in df.columns]
    if not present:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    vals = pd.concat([_num(df, c) for c in present], axis=1)
    counts = vals.notna().sum(axis=1)
    std = vals.std(axis=1, ddof=0, skipna=True)
    return std.where(counts >= 2)


def _tier_weighted_save(df):
    if not _has(df, ["Save rate, %_s1", "tier_s1"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    save = _num(df, "Save rate, %_s1").clip(lower=60.5, upper=78.42)
    tier = _num(df, "tier_s1")
    return save * (9 - tier) / 8.0


def _age_peak_distance_sq(df):
    if not _has(df, ["age_s1"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    age = _num(df, "age_s1")
    return (age - 28) ** 2


def build_derived_features(df):
    series_list = [
        _market_value_rank(df),
        _paid_share(df),
        _moves_per_career_year(df),
        _aerial_mean(df),
        _prevented_dispersion(df),
        _tier_weighted_save(df),
        _age_peak_distance_sq(df),
    ]
    names = [
        "market_value_end_log_pct_rank_s1",
        "paid_transfer_share_s1",
        "career_moves_per_career_year_s1",
        "aerial_duels_won_per90_mean_observed",
        "prevented_goals_dispersion_observed",
        "tier_weighted_save_rate_s1",
        "age_s1_peak_distance_sq",
    ]
    out = pd.concat(series_list, axis=1)
    out.columns = names
    return out.reindex(df.index)