def _get_numeric(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_raw(df, name):
    if name in df.columns:
        return df[name]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _fmt_key_part(v):
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return str(int(v))
    return str(v)


def _position_by_destination_tier(df):
    pos = _get_raw(df, "pos_primary_s1")
    tier = _get_raw(df, "tier_d")
    out = pd.Series(np.nan, index=df.index, dtype=object)
    mask = pos.notna() & tier.notna()
    if mask.any():
        out.loc[mask] = [
            f"{_fmt_key_part(p)}|{_fmt_key_part(t)}"
            for p, t in zip(pos[mask], tier[mask])
        ]
    return out


def _box_touch_conversion_recent(df):
    touches = _get_numeric(df, "Touches in box per 90_s1")
    conv = _get_numeric(df, "Goal conversion, %_s1")
    return touches * conv / 100.0


def _xa_per_key_pass_recent(df):
    xa = _get_numeric(df, "xA per 90_s1")
    kp = _get_numeric(df, "Key passes per 90_s1")
    result = pd.Series(np.nan, index=df.index, dtype=float)
    valid = kp > 0
    result[valid] = xa[valid] / kp[valid]
    return result


def _defensive_duel_wins_per_90_recent(df):
    dd = _get_numeric(df, "Defensive duels per 90_s1")
    ddw = _get_numeric(df, "Defensive duels won, %_s1")
    return dd * ddw / 100.0


def _dribble_success_trend_slope(df):
    cols = [f"Successful dribbles, %_s{k}" for k in range(1, 6)]
    Y = np.column_stack([_get_numeric(df, c).to_numpy() for c in cols])
    result = np.full(len(df), np.nan, dtype=float)
    for i in range(Y.shape[0]):
        row = Y[i]
        obs = ~np.isnan(row)
        if obs.sum() < 2:
            continue
        ks = np.arange(1, 6)[obs]
        t = -ks.astype(float)
        y = row[obs]
        result[i] = np.polyfit(t, y, 1)[0]
    return pd.Series(result, index=df.index, dtype=float)


def _tier_adjusted_box_presence(df):
    touches = _get_numeric(df, "Touches in box per 90_s1")
    tier_s1 = _get_numeric(df, "tier_s1")
    tier_d = _get_numeric(df, "tier_d")
    result = pd.Series(np.nan, index=df.index, dtype=float)
    valid = touches.notna() & tier_s1.notna() & tier_d.notna() & (tier_d > 0)
    result[valid] = touches[valid] * (tier_s1[valid] / tier_d[valid])
    return result


def _penalty_goals_per_90_recent(df):
    goals = _get_numeric(df, "Goals per 90_s1")
    npg = _get_numeric(df, "Non-penalty goals per 90_s1")
    return goals - npg


def _xg_recent_vs_history_by_age(df):
    s1 = _get_numeric(df, "xG per 90_s1")
    older_cols = [f"xG per 90_s{k}" for k in range(2, 6)]
    older = pd.concat([_get_numeric(df, c) for c in older_cols], axis=1)
    cnt = older.notna().sum(axis=1)
    total = older.sum(axis=1, min_count=1)
    hist_mean = pd.Series(np.nan, index=df.index, dtype=float)
    has_hist = cnt > 0
    hist_mean[has_hist] = total[has_hist] / cnt[has_hist]
    age = _get_numeric(df, "age_s1")
    result = pd.Series(np.nan, index=df.index, dtype=float)
    valid = s1.notna() & hist_mean.notna() & age.notna() & (age > 0)
    result[valid] = (s1[valid] - hist_mean[valid]) / age[valid]
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["position_by_destination_tier"] = _position_by_destination_tier(df)
    out["box_touch_conversion_recent"] = _box_touch_conversion_recent(df)
    out["xa_per_key_pass_recent"] = _xa_per_key_pass_recent(df)
    out["defensive_duel_wins_per_90_recent"] = _defensive_duel_wins_per_90_recent(df)
    out["dribble_success_trend_slope"] = _dribble_success_trend_slope(df)
    out["tier_adjusted_box_presence"] = _tier_adjusted_box_presence(df)
    out["penalty_goals_per_90_recent"] = _penalty_goals_per_90_recent(df)
    out["xg_recent_vs_history_by_age"] = _xg_recent_vs_history_by_age(df)
    return out