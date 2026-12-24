SLOTS = [1, 2, 3, 4, 5]


def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_name(base, k):
    return f"{base}_s{k}"


def _slot_frame(df, base, slots=SLOTS):
    cols = {}
    for k in slots:
        s = _numeric_col(df, _slot_name(base, k))
        if s is not None:
            cols[k] = s
    if not cols:
        return None
    return pd.DataFrame(cols, index=df.index)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _finishing_overperformance_mean_obs(df):
    goals = _slot_frame(df, "Goals per 90")
    xg = _slot_frame(df, "xG per 90")
    if goals is None or xg is None:
        return _nan_series(df)
    common = [k for k in goals.columns if k in xg.columns]
    if not common:
        return _nan_series(df)
    g = goals[common]
    x = xg[common]
    diff = (g - x).where(g.notna() & x.notna())
    return diff.mean(axis=1, skipna=True)


def _non_penalty_goal_share_mean_obs(df):
    np_goals = _slot_frame(df, "Non-penalty goals per 90")
    goals = _slot_frame(df, "Goals per 90")
    if np_goals is None or goals is None:
        return _nan_series(df)
    common = [k for k in np_goals.columns if k in goals.columns]
    if not common:
        return _nan_series(df)
    n = np_goals[common]
    g = goals[common]
    valid = n.notna() & g.notna() & (g > 0)
    share = (n / g.where(g > 0)).where(valid)
    return share.mean(axis=1, skipna=True)


def _xa_share_of_expected_involvement_obs(df):
    xa = _slot_frame(df, "xA per 90")
    xg = _slot_frame(df, "xG per 90")
    if xa is None or xg is None:
        return _nan_series(df)
    A = xa.mean(axis=1, skipna=True)
    G = xg.mean(axis=1, skipna=True)
    denom = A + G
    valid = A.notna() & G.notna() & (denom > 0)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out[valid] = A[valid] / denom[valid]
    return out


def _recent_gap(df, base):
    latest = _numeric_col(df, _slot_name(base, 1))
    if latest is None:
        return _nan_series(df)
    older = _slot_frame(df, base, slots=[2, 3, 4, 5])
    if older is None:
        return _nan_series(df)
    older_mean = older.mean(axis=1, skipna=True)
    return (latest - older_mean).where(latest.notna() & older_mean.notna())


def _goal_conversion_recent_gap(df):
    return _recent_gap(df, "Goal conversion, %")


def _box_touch_recent_gap(df):
    return _recent_gap(df, "Touches in box per 90")


def _offensive_duels_won_per90_mean_obs(df):
    duels = _slot_frame(df, "Offensive duels per 90")
    pct = _slot_frame(df, "Offensive duels won, %")
    if duels is None or pct is None:
        return _nan_series(df)
    common = [k for k in duels.columns if k in pct.columns]
    if not common:
        return _nan_series(df)
    d = duels[common]
    p = pct[common]
    won = (d * p / 100.0).where(d.notna() & p.notna())
    return won.mean(axis=1, skipna=True)


def _log10_market_value_pre_transfer(df):
    mv = _numeric_col(df, "mv_pre_transfer_eur")
    if mv is None:
        return _nan_series(df)
    return np.log10(mv.where(mv > 0))


def _club_tier_move_delta_vs_s1(df):
    tier_d = _numeric_col(df, "club_tier_d")
    tier_s1 = _numeric_col(df, "club_tier_s1")
    if tier_d is None or tier_s1 is None:
        return _nan_series(df)
    return (tier_d - tier_s1).where(tier_d.notna() & tier_s1.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["finishing_overperformance_mean_obs"] = _finishing_overperformance_mean_obs(df)
    out["non_penalty_goal_share_mean_obs"] = _non_penalty_goal_share_mean_obs(df)
    out["xa_share_of_expected_involvement_obs"] = _xa_share_of_expected_involvement_obs(df)
    out["goal_conversion_recent_gap"] = _goal_conversion_recent_gap(df)
    out["box_touch_recent_gap"] = _box_touch_recent_gap(df)
    out["offensive_duels_won_per90_mean_obs"] = _offensive_duels_won_per90_mean_obs(df)
    out["log10_market_value_pre_transfer"] = _log10_market_value_pre_transfer(df)
    out["club_tier_move_delta_vs_s1"] = _club_tier_move_delta_vs_s1(df)
    return out