def _to_num(s):
    return pd.to_numeric(s, errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _slot_numbers(df, bases):
    ks = set()
    for base in bases:
        prefix = base + "_s"
        for c in df.columns:
            if isinstance(c, str) and c.startswith(prefix):
                tail = c[len(prefix):]
                if tail.isdigit():
                    ks.add(int(tail))
    return sorted(ks)


def _slot_matrix(df, base, ks):
    data = {}
    for k in ks:
        col = f"{base}_s{k}"
        if col in df.columns:
            data[k] = _to_num(df[col])
        else:
            data[k] = pd.Series(np.nan, index=df.index, dtype="float64")
    if not data:
        return pd.DataFrame(index=df.index, dtype="float64")
    return pd.DataFrame(data, index=df.index, dtype="float64")


def _feature_save_rate_minus_expected(df):
    name = "save_rate_minus_expected_save_rate_observed_mean"
    bases = ["Save rate, %", "Shots against per 90", "xG against per 90"]
    if not _has_cols(df, [f"{b}_s{k}" for b in bases for k in _slot_numbers(df, bases)]) or not _slot_numbers(df, bases):
        return name, _nan_series(df)
    ks = _slot_numbers(df, bases)
    save = _slot_matrix(df, "Save rate, %", ks)
    shots = _slot_matrix(df, "Shots against per 90", ks)
    xg = _slot_matrix(df, "xG against per 90", ks)
    valid = save.notna() & shots.notna() & xg.notna() & (shots > 0)
    shots_safe = shots.where(shots > 0)
    expected = 100.0 * (1.0 - xg / shots_safe)
    gap = (save - expected).where(valid)
    return name, gap.mean(axis=1, skipna=True)


def _feature_market_value_ratio(df):
    name = "market_value_to_career_peak_fee_ratio_s1"
    cols = ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1"]
    if not _has_cols(df, cols):
        return name, _nan_series(df)
    mv = _to_num(df["mv_start_eur_s1"])
    peak = _to_num(df["tm_prior_max_fee_eur_s1"])
    valid = (mv > 0) & (peak > 0)
    ratio = (mv / peak.where(peak > 0)).where(valid)
    return name, ratio


def _feature_aerial_won(df):
    name = "aerial_duels_won_per90_observed_mean"
    bases = ["Aerial duels per 90", "Aerial duels won, %"]
    ks = _slot_numbers(df, bases)
    if not ks:
        return name, _nan_series(df)
    per90 = _slot_matrix(df, "Aerial duels per 90", ks)
    pct = _slot_matrix(df, "Aerial duels won, %", ks)
    valid = per90.notna() & pct.notna()
    won = (per90 * pct / 100.0).where(valid)
    return name, won.mean(axis=1, skipna=True)


def _feature_club_tier_mean(df):
    name = "club_tier_observed_mean"
    bases = ["club_tier"]
    ks = _slot_numbers(df, bases)
    if not ks:
        return name, _nan_series(df)
    tiers = _slot_matrix(df, "club_tier", ks)
    return name, tiers.mean(axis=1, skipna=True)


def _feature_paid_transfer_share(df):
    name = "paid_transfer_share_of_prior_moves_s1"
    cols = ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]
    if not _has_cols(df, cols):
        return name, _nan_series(df)
    paid = _to_num(df["tm_prior_paid_transfer_count_s1"])
    moves = _to_num(df["tm_prior_move_count_s1"])
    share = (paid / moves.where(moves > 0)).where(moves > 0)
    return name, share


def _feature_injury_rate(df):
    name = "injury_spells_per_10_matches_observed"
    bases = ["inj_count", "matches"]
    ks = _slot_numbers(df, bases)
    if not ks:
        return name, _nan_series(df)
    inj = _slot_matrix(df, "inj_count", ks)
    matches = _slot_matrix(df, "matches", ks)
    valid = inj.notna() & matches.notna() & (matches > 0)
    rate = (10.0 * inj / matches.where(matches > 0)).where(valid)
    return name, rate.mean(axis=1, skipna=True)


def _feature_prevented_goals_std(df):
    name = "prevented_goals_std_observed"
    bases = ["Prevented goals per 90"]
    ks = _slot_numbers(df, bases)
    if not ks:
        return name, _nan_series(df)
    pg = _slot_matrix(df, "Prevented goals per 90", ks)
    count = pg.notna().sum(axis=1)
    std = pg.std(axis=1, ddof=0, skipna=True)
    return name, std.where(count >= 2)


def _feature_career_moves_per_year(df):
    name = "career_moves_per_year_s1"
    cols = ["tm_prior_move_count_s1", "age_s1"]
    if not _has_cols(df, cols):
        return name, _nan_series(df)
    moves = _to_num(df["tm_prior_move_count_s1"])
    age = _to_num(df["age_s1"])
    rate = (moves / age.where(age > 0)).where(age > 0)
    return name, rate


def _feature_long_pass_range(df):
    name = "long_pass_length_range_observed"
    bases = ["Average long pass length, m"]
    ks = _slot_numbers(df, bases)
    if not ks:
        return name, _nan_series(df)
    lp = _slot_matrix(df, "Average long pass length, m", ks)
    count = lp.notna().sum(axis=1)
    rng = lp.max(axis=1, skipna=True) - lp.min(axis=1, skipna=True)
    return name, rng.where(count >= 2)


def derive_features(df):
    builders = [
        _feature_save_rate_minus_expected,
        _feature_market_value_ratio,
        _feature_aerial_won,
        _feature_club_tier_mean,
        _feature_paid_transfer_share,
        _feature_injury_rate,
        _feature_prevented_goals_std,
        _feature_career_moves_per_year,
        _feature_long_pass_range,
    ]
    out = {}
    for build in builders:
        name, series = build(df)
        out[name] = series.astype("float64")
    return pd.DataFrame(out, index=df.index)