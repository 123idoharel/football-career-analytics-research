def _series(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _all_present(df, names):
    return all(n in df.columns for n in names)


def _safe_log(x):
    pos = x > 0
    vals = np.log(np.where(pos, x, 1.0))
    return pd.Series(np.where(pos, vals, np.nan), index=x.index, dtype="float64")


def _slot_indices(df, bases):
    found = set()
    for col in df.columns:
        if not isinstance(col, str):
            continue
        for b in bases:
            prefix = b + "_s"
            if col.startswith(prefix):
                suffix = col[len(prefix):]
                if suffix.isdigit():
                    found.add(int(suffix))
    return sorted(found)


def _feat_valuation_peak_ratio(df):
    name = "valuation_peak_ratio_by_transfer_history_s1"
    base = ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1", "tm_prior_paid_transfer_count_s1"]
    if not _all_present(df, base):
        return name, pd.Series(np.nan, index=df.index, dtype="float64")
    mv = _series(df, "mv_start_eur_s1")
    mf = _series(df, "tm_prior_max_fee_eur_s1")
    cnt = _series(df, "tm_prior_paid_transfer_count_s1")
    valid = (mv > 0) & (mf > 0) & cnt.notna()
    lm = _safe_log(mv)
    lf = _safe_log(mf)
    lc = np.log1p(np.where(cnt > -1, cnt, np.nan))
    res = (lm - lf) * lc
    res = pd.Series(np.where(valid, res, np.nan), index=df.index, dtype="float64")
    return name, res


def _feat_two_way_duel_balance(df):
    name = "two_way_duel_win_balance_mean_observed"
    dw_b = "Defensive duels won, %"
    ow_b = "Offensive duels won, %"
    dd_b = "Defensive duels per 90"
    od_b = "Offensive duels per 90"
    bases = [dw_b, ow_b, dd_b, od_b]
    slots = _slot_indices(df, bases)
    if not slots:
        return name, pd.Series(np.nan, index=df.index, dtype="float64")
    cols = []
    for k in slots:
        dw = _series(df, f"{dw_b}_s{k}")
        ow = _series(df, f"{ow_b}_s{k}")
        dd = _series(df, f"{dd_b}_s{k}")
        od = _series(df, f"{od_b}_s{k}")
        valid = dw.notna() & ow.notna() & dd.notna() & od.notna() & (od > 0) & (dd > 0)
        den = (dd + od).where(valid)
        num = dw * dd + ow * od
        val = (num / den).where(valid)
        cols.append(pd.Series(val.values, index=df.index, dtype="float64"))
    mat = pd.concat(cols, axis=1)
    res = mat.mean(axis=1, skipna=True)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_defensive_duels_won_per_90(df):
    name = "defensive_duels_won_per_90_s1"
    dd = _series(df, "Defensive duels per 90_s1")
    dw = _series(df, "Defensive duels won, %_s1")
    res = dd * dw / 100.0
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_interception_share(df):
    name = "interception_share_of_defensive_actions_s1"
    ic = _series(df, "PAdj Interceptions_s1")
    sda = _series(df, "Successful defensive actions per 90_s1")
    valid = sda.notna() & (sda > 0) & ic.notna()
    den = sda.where(valid)
    res = (ic / den).where(valid)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_progressive_distribution(df):
    name = "progressive_distribution_mean_observed"
    ftp_b = "Passes to final third per 90"
    acc_b = "Accurate passes to final third, %"
    slots = _slot_indices(df, [ftp_b, acc_b])
    if not slots:
        return name, pd.Series(np.nan, index=df.index, dtype="float64")
    cols = []
    for k in slots:
        ftp = _series(df, f"{ftp_b}_s{k}")
        acc = _series(df, f"{acc_b}_s{k}")
        valid = ftp.notna() & acc.notna()
        eff = (ftp * acc / 100.0).where(valid)
        cols.append(pd.Series(eff.values, index=df.index, dtype="float64"))
    mat = pd.concat(cols, axis=1)
    res = mat.mean(axis=1, skipna=True)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_club_standing_gain(df):
    name = "club_standing_gain_with_valuation_sign"
    t1 = _series(df, "club_tier_s1")
    t2 = _series(df, "club_tier_s2")
    mv1 = _series(df, "mv_start_eur_s1")
    mv2 = _series(df, "mv_start_eur_s2")
    valid = (
        t1.notna() & t2.notna() & mv1.notna() & mv2.notna()
        & (mv1 > 0) & (mv2 > 0)
    )
    diff_log = _safe_log(mv1) - _safe_log(mv2)
    sgn = np.sign(diff_log)
    res = (t2 - t1) * sgn
    res = pd.Series(np.where(valid, res, np.nan), index=df.index, dtype="float64")
    return name, res


def build_derived_features(df):
    builders = [
        _feat_valuation_peak_ratio,
        _feat_two_way_duel_balance,
        _feat_defensive_duels_won_per_90,
        _feat_interception_share,
        _feat_progressive_distribution,
        _feat_club_standing_gain,
    ]
    out = {}
    for fn in builders:
        name, series = fn(df)
        out[name] = series
    return pd.DataFrame(out, index=df.index)