def _resolve(df, candidates):
    for c in candidates:
        if c in df.columns:
            return c
    return None


def _num(df, candidates):
    c = _resolve(df, candidates)
    if c is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[c], errors="coerce").astype("float64")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_log(x):
    vals = np.log(x.where(x > 0))
    return pd.Series(vals, index=x.index, dtype="float64")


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


def _slot_col(base, k):
    return base + "_s" + str(k)


def _feat_valuation_peak_ratio(df):
    name = "valuation_peak_ratio_by_transfer_history_s1"
    mv = _num(df, ["mv_start_eur_s1"])
    mf = _num(df, ["tm_prior_max_fee_eur_s1"])
    cnt = _num(df, ["tm_prior_paid_transfer_count_s1"])
    valid = (mv > 0) & (mf > 0) & cnt.notna() & (cnt >= 0)
    lm = _safe_log(mv)
    lf = _safe_log(mf)
    lc = np.log1p(cnt.where(valid))
    res = ((lm - lf) * lc).where(valid)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_two_way_duel_balance(df):
    name = "two_way_duel_win_balance_mean_observed"
    dw_b = "Defensive duels won, %"
    ow_b = "Offensive duels won, %"
    dd_b = "Defensive duels per 90"
    od_b = "Offensive duels per 90"
    slots = _slot_indices(df, [dw_b, ow_b, dd_b, od_b])
    if not slots:
        return name, _nan_series(df)
    cols = []
    for k in slots:
        dw = _num(df, [_slot_col(dw_b, k)])
        ow = _num(df, [_slot_col(ow_b, k)])
        dd = _num(df, [_slot_col(dd_b, k)])
        od = _num(df, [_slot_col(od_b, k)])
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
    dd_b = "Defensive duels per 90"
    dw_b = "Defensive duels won, %"
    dd = _num(df, [_slot_col(dd_b, 1), dd_b])
    dw = _num(df, [_slot_col(dw_b, 1), dw_b])
    res = dd * dw / 100.0
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_interception_share(df):
    name = "interception_share_of_defensive_actions_s1"
    ic_b = "PAdj Interceptions"
    sda_b = "Successful defensive actions per 90"
    ic = _num(df, [_slot_col(ic_b, 1), ic_b])
    sda = _num(df, [_slot_col(sda_b, 1), sda_b])
    valid = sda.notna() & (sda > 0) & ic.notna()
    res = (ic / sda.where(valid)).where(valid)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_progressive_distribution(df):
    name = "progressive_distribution_mean_observed"
    ftp_b = "Passes to final third per 90"
    acc_b = "Accurate passes to final third, %"
    slots = _slot_indices(df, [ftp_b, acc_b])
    if not slots:
        return name, _nan_series(df)
    cols = []
    for k in slots:
        ftp = _num(df, [_slot_col(ftp_b, k)])
        acc = _num(df, [_slot_col(acc_b, k)])
        valid = ftp.notna() & acc.notna()
        eff = (ftp * acc / 100.0).where(valid)
        cols.append(pd.Series(eff.values, index=df.index, dtype="float64"))
    mat = pd.concat(cols, axis=1)
    res = mat.mean(axis=1, skipna=True)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


def _feat_club_standing_gain(df):
    name = "club_standing_gain_with_valuation_sign"
    t1 = _num(df, ["club_tier_s1"])
    t2 = _num(df, ["club_tier_s2"])
    mv1 = _num(df, ["mv_start_eur_s1"])
    mv2 = _num(df, ["mv_start_eur_s2"])
    valid = (
        t1.notna() & t2.notna() & mv1.notna() & mv2.notna()
        & (mv1 > 0) & (mv2 > 0)
    )
    sgn = np.sign(_safe_log(mv1) - _safe_log(mv2))
    res = ((t2 - t1) * sgn).where(valid)
    return name, pd.Series(res.values, index=df.index, dtype="float64")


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