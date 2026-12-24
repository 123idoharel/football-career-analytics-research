def _safe_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return None


def _slot_matrix(df, prefix, slots=(1, 2, 3, 4, 5), suffix=""):
    cols = []
    for k in slots:
        name = f"{prefix}_s{k}" if suffix == "" else f"{prefix}{suffix}_s{k}"
        cols.append(_safe_col(df, name))
    return cols


def _required_present(df, names):
    return all(n in df.columns for n in names)


def compute_elite_shot_regime_share_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    shots = [f"Shots per 90_s{k}" for k in range(1, 6)]
    acc = [f"Shots on target, %_s{k}" for k in range(1, 6)]
    if not _required_present(df, shots + acc):
        return out
    flags_sum = pd.Series(0.0, index=df.index)
    valid_cnt = pd.Series(0.0, index=df.index)
    for s, a in zip(shots, acc):
        sv = pd.to_numeric(df[s], errors="coerce")
        av = pd.to_numeric(df[a], errors="coerce")
        both = sv.notna() & av.notna()
        flag = ((sv >= 2.44) & (av >= 40)).astype(float)
        flags_sum = flags_sum + flag.where(both, 0.0)
        valid_cnt = valid_cnt + both.astype(float)
    res = flags_sum / valid_cnt.replace(0, np.nan)
    return res.where(valid_cnt >= 1)


def compute_aerial_dominance_regime_share_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    aer = [f"Aerial duels per 90_s{k}" for k in range(1, 6)]
    won = [f"Aerial duels won, %_s{k}" for k in range(1, 6)]
    if not _required_present(df, aer + won):
        return out
    flags_sum = pd.Series(0.0, index=df.index)
    valid_cnt = pd.Series(0.0, index=df.index)
    for a_col, w_col in zip(aer, won):
        av = pd.to_numeric(df[a_col], errors="coerce")
        wv = pd.to_numeric(df[w_col], errors="coerce")
        both = av.notna() & wv.notna()
        flag = ((av >= 6.75) & (wv >= 41.33)).astype(float)
        flags_sum = flags_sum + flag.where(both, 0.0)
        valid_cnt = valid_cnt + both.astype(float)
    res = flags_sum / valid_cnt.replace(0, np.nan)
    return res.where(valid_cnt >= 1)


def compute_xg_drawdown_from_peak_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    xg = [f"xG per 90_s{k}" for k in range(1, 6)]
    if not _required_present(df, xg):
        return out
    mat = pd.concat([pd.to_numeric(df[c], errors="coerce") for c in xg], axis=1)
    s1 = mat.iloc[:, 0]
    peak = mat.max(axis=1, skipna=True)
    res = peak - s1
    return res.where(s1.notna() & mat.notna().any(axis=1))


def compute_progressive_carry_regime_share_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    pr = [f"Progressive runs per 90_s{k}" for k in range(1, 6)]
    if not _required_present(df, pr):
        return out
    mat = pd.concat([pd.to_numeric(df[c], errors="coerce") for c in pr], axis=1)
    nonnull = mat.notna().sum(axis=1).astype(float)
    flagged = (mat >= 1.94).sum(axis=1).astype(float)
    res = flagged / nonnull.replace(0, np.nan)
    return res.where(nonnull >= 1)


def compute_offensive_duel_volume_shift_s1_vs_prior(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    od = [f"Offensive duels per 90_s{k}" for k in range(1, 6)]
    if not _required_present(df, od):
        return out
    s1 = pd.to_numeric(df[od[0]], errors="coerce")
    prior = pd.concat([pd.to_numeric(df[c], errors="coerce") for c in od[1:]], axis=1)
    prior_mean = prior.mean(axis=1, skipna=True)
    prior_cnt = prior.notna().sum(axis=1)
    res = s1 - prior_mean
    return res.where(s1.notna() & (prior_cnt >= 1))


def compute_box_arrival_outlier_flag_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    col = "Touches in box per 90_s1"
    if col not in df.columns:
        return out
    v = pd.to_numeric(df[col], errors="coerce")
    flag = (v >= 4.896).astype(float)
    return flag.where(v.notna())


def compute_box_touch_consistency_cv_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    tb = [f"Touches in box per 90_s{k}" for k in range(1, 6)]
    if not _required_present(df, tb):
        return out
    mat = pd.concat([pd.to_numeric(df[c], errors="coerce") for c in tb], axis=1)
    cnt = mat.notna().sum(axis=1)
    mean = mat.mean(axis=1, skipna=True)
    std = mat.std(axis=1, skipna=True, ddof=1)
    res = std / mean.replace(0, np.nan)
    return res.where((cnt >= 2) & (mean != 0))


def derive_forward_features(df):
    feats = pd.DataFrame(index=df.index)
    feats["elite_shot_regime_share_observed"] = compute_elite_shot_regime_share_observed(df)
    feats["aerial_dominance_regime_share_observed"] = compute_aerial_dominance_regime_share_observed(df)
    feats["xg_drawdown_from_peak_observed"] = compute_xg_drawdown_from_peak_observed(df)
    feats["progressive_carry_regime_share_observed"] = compute_progressive_carry_regime_share_observed(df)
    feats["offensive_duel_volume_shift_s1_vs_prior"] = compute_offensive_duel_volume_shift_s1_vs_prior(df)
    feats["box_arrival_outlier_flag_s1"] = compute_box_arrival_outlier_flag_s1(df)
    feats["box_touch_consistency_cv_observed"] = compute_box_touch_consistency_cv_observed(df)
    return feats


def f(df):
    return derive_forward_features(df)