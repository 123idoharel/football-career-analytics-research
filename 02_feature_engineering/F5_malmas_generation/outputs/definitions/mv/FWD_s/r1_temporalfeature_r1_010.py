def _num(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den, require_positive_den=False):
    if require_positive_den:
        den_ok = den.where(den > 0)
    else:
        den_ok = den.where(den != 0)
    return num / den_ok


def _zscore_within_group(s, grp):
    g = s.groupby(grp)
    mu = g.transform("mean")
    sd = g.transform("std").replace(0, np.nan)
    return (s - mu) / sd


def _valuation_vs_output_gap_tier(df):
    mv = _num(df, "mv_season_end_eur")
    gpn = _num(df, "Goals per 90")
    if mv is None or gpn is None or "tier" not in df.columns:
        return None
    tier = df["tier"]
    lv = np.log(mv.where(mv > 0))
    z_lv = _zscore_within_group(lv, tier)
    z_lg = _zscore_within_group(gpn, tier)
    return z_lv - z_lg


def _remaining_peak_years(df):
    age = _num(df, "age")
    if age is None:
        return None
    return (28 - age).clip(lower=0)


def _injury_days_share_of_season(df):
    inj = _num(df, "inj_days_out")
    if inj is None:
        return None
    return inj / 365.0


def _shots_on_target_per_90(df):
    shots = _num(df, "Shots per 90")
    sot_pct = _num(df, "Shots on target, %")
    if shots is None or sot_pct is None:
        return None
    return shots * sot_pct / 100.0


def _box_touch_goal_yield(df):
    touches = _num(df, "Touches in box per 90")
    conv = _num(df, "Goal conversion, %")
    if touches is None or conv is None:
        return None
    return touches * conv / 100.0


def _head_goal_share(df):
    head = _num(df, "Head goals per 90")
    gpn = _num(df, "Goals per 90")
    if head is None or gpn is None:
        return None
    return _safe_ratio(head, gpn, require_positive_den=True)


def _non_penalty_goal_share(df):
    npg = _num(df, "Non-penalty goals per 90")
    gpn = _num(df, "Goals per 90")
    if npg is None or gpn is None:
        return None
    return _safe_ratio(npg, gpn, require_positive_den=True)


def _xa_per_shot_assist(df):
    xa = _num(df, "xA per 90")
    sa = _num(df, "Shot assists per 90")
    if xa is None or sa is None:
        return None
    return _safe_ratio(xa, sa, require_positive_den=True)


def derive_features(df):
    builders = [
        ("valuation_vs_output_gap_tier", _valuation_vs_output_gap_tier),
        ("remaining_peak_years", _remaining_peak_years),
        ("injury_days_share_of_season", _injury_days_share_of_season),
        ("shots_on_target_per_90", _shots_on_target_per_90),
        ("box_touch_goal_yield", _box_touch_goal_yield),
        ("head_goal_share", _head_goal_share),
        ("non_penalty_goal_share", _non_penalty_goal_share),
        ("xa_per_shot_assist", _xa_per_shot_assist),
    ]

    out = pd.DataFrame(index=df.index)
    for name, fn in builders:
        res = fn(df)
        if res is None:
            res = pd.Series(np.nan, index=df.index)
        out[name] = pd.Series(res, index=df.index).astype(float)
    return out