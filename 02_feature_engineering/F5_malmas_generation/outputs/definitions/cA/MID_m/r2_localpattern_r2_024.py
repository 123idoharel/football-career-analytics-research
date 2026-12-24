def _slot_numbers(df, bases):
    found = set()
    for base in bases:
        prefix = base + "_s"
        for col in df.columns:
            if isinstance(col, str) and col.startswith(prefix):
                suffix = col[len(prefix):]
                if suffix.isdigit():
                    found.add(int(suffix))
    return sorted(found)


def _mat(df, base, slots):
    out = {}
    for k in slots:
        col = f"{base}_s{k}"
        if col in df.columns:
            out[k] = pd.to_numeric(df[col], errors="coerce").astype(float)
        else:
            out[k] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(out, index=df.index, columns=slots, dtype=float)


def _s1(df, base):
    return _mat(df, base, [1])[1]


def _nan(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _f_long_pass_share(df):
    bases = ["Passes per 90", "Long passes per 90"]
    slots = _slot_numbers(df, bases)
    if not slots:
        return _nan(df)
    P = _mat(df, bases[0], slots)
    L = _mat(df, bases[1], slots)
    both = P.notna() & L.notna()
    P_ = P.where(both)
    L_ = L.where(both)
    P_pos = P_.where(P_ > 0)
    shares = (L_ / P_pos).where(both)
    hist_mean = shares.mean(axis=1)
    s1 = shares[1] if 1 in slots else _nan(df)
    return s1 - hist_mean


def _f_finishing_consistency(df):
    bases = ["Goals per 90", "xG per 90"]
    slots = _slot_numbers(df, bases)
    if not slots:
        return _nan(df)
    G = _mat(df, bases[0], slots)
    X = _mat(df, bases[1], slots)
    d = (G - X).where(G.notna() & X.notna())
    cnt = d.notna().sum(axis=1)
    std = d.std(axis=1, ddof=1)
    mean = d.mean(axis=1)
    denom = mean.abs().where(mean != 0)
    out = std / denom
    return out.where(cnt >= 2)


def _f_duel_quality_balance(df):
    off = _s1(df, "Offensive duels won, %")
    dfn = _s1(df, "Defensive duels won, %")
    return off - dfn


def _f_availability_ratio(df):
    bases = ["minutes", "inj_days_out"]
    slots = _slot_numbers(df, bases)
    if not slots:
        return _nan(df)
    M = _mat(df, bases[0], slots)
    I = _mat(df, bases[1], slots)
    valid = M.notna() & I.notna()
    m_sum = M.where(valid).sum(axis=1, min_count=1)
    i_sum = I.where(valid).sum(axis=1, min_count=1)
    # Simplified availability index: played minutes vs. played + injury-days lost
    denom = m_sum + i_sum
    return m_sum / denom.where(denom > 0)


def _f_dribble_ratio(df):
    base = "Successful dribbles, %"
    slots = _slot_numbers(df, [base])
    if not slots:
        return _nan(df)
    D = _mat(df, base, slots)
    s1 = D[1] if 1 in slots else _nan(df)
    mean = D.mean(axis=1)
    return s1 / mean.where(mean > 0)


def _f_aerial_share(df):
    aer = _s1(df, "Aerial duels per 90")
    won = _s1(df, "Aerial duels won, %")
    dfn = _s1(df, "Defensive duels per 90")
    off = _s1(df, "Offensive duels per 90")
    num = aer * won / 100
    den = aer + dfn + off
    return num / den.where(den > 0)


def _f_xa_per_key_pass(df):
    bases = ["xA per 90", "Key passes per 90"]
    slots = _slot_numbers(df, bases)
    if not slots:
        return _nan(df)
    X = _mat(df, bases[0], slots)
    K = _mat(df, bases[1], slots)
    K_pos = K.where(K > 0)
    ratio = (X / K_pos).where(X.notna() & K_pos.notna())
    return ratio.mean(axis=1)


def _f_tier_step_up(df):
    base = "tier"
    slots = _slot_numbers(df, [base])
    if not slots:
        return _nan(df)
    T = _mat(df, base, slots)
    cnt = T.notna().sum(axis=1)
    T_desc = T[sorted(slots, reverse=True)]
    oldest = T_desc.bfill(axis=1).iloc[:, 0]
    s1 = T[1] if 1 in slots else _nan(df)
    return (oldest - s1).where((cnt >= 2) & s1.notna())


def _f_progressive_accuracy(df):
    bases = ["Accurate progressive passes, %", "Progressive passes per 90"]
    slots = _slot_numbers(df, bases)
    if not slots:
        return _nan(df)
    A = _mat(df, bases[0], slots)
    Pg = _mat(df, bases[1], slots)
    valid = A.notna() & Pg.notna()
    prog_v = Pg.where(valid)
    num = (A.where(valid) / 100 * prog_v).sum(axis=1, min_count=1)
    den = prog_v.sum(axis=1, min_count=1)
    return num / den.where(den > 0)


def _f_shots_on_target_weighted(df):
    bases = ["Shots on target, %", "Shots per 90"]
    slots = _slot_numbers(df, bases)
    if not slots:
        return _nan(df)
    SOT = _mat(df, bases[0], slots)
    Sh = _mat(df, bases[1], slots)
    valid = SOT.notna() & Sh.notna()
    sh_v = Sh.where(valid)
    num = (SOT.where(valid) / 100 * sh_v).sum(axis=1, min_count=1)
    den = sh_v.sum(axis=1, min_count=1)
    return num / den.where(den > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["long_pass_share_recent_vs_history_obs"] = _f_long_pass_share(df)
    out["finishing_overperformance_consistency_obs"] = _f_finishing_consistency(df)
    out["duel_quality_balance_s1"] = _f_duel_quality_balance(df)
    out["availability_ratio_obs"] = _f_availability_ratio(df)
    out["dribble_success_ratio_recent_to_mean_obs"] = _f_dribble_ratio(df)
    out["aerial_win_volume_share_s1"] = _f_aerial_share(df)
    out["xA_per_key_pass_mean_obs"] = _f_xa_per_key_pass(df)
    out["tier_step_up_s1_vs_oldest_obs"] = _f_tier_step_up(df)
    out["progressive_pass_load_weighted_accuracy_obs"] = _f_progressive_accuracy(df)
    out["shots_on_target_volume_weighted_obs"] = _f_shots_on_target_weighted(df)
    return out