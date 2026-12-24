def _slot_columns(df, template):
    prefix = template.split("<k>")[0]
    slots = {}
    for col in df.columns:
        if isinstance(col, str) and col.startswith(prefix):
            tail = col[len(prefix):]
            if tail.isdigit() and int(tail) >= 1:
                slots[int(tail)] = col
    return dict(sorted(slots.items()))


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, template):
    slots = _slot_columns(df, template)
    if not slots:
        return None
    wide = pd.DataFrame(index=df.index)
    for k, col in slots.items():
        wide[k] = pd.to_numeric(df[col], errors="coerce").astype(float)
    return wide


def _single_value(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _mv_log_volatility_observed(df):
    wide = _slot_frame(df, "mv_season_end_eur_s<k>")
    if wide is None:
        return _nan_series(df)
    pos = wide.where(wide > 0)
    logs = np.log(pos)
    count = logs.count(axis=1)
    vol = logs.std(axis=1, ddof=0)
    return vol.where(count >= 2)


def _mv_drawdown_from_observed_peak_log(df):
    wide = _slot_frame(df, "mv_season_end_eur_s<k>")
    if wide is None or 1 not in wide.columns:
        return _nan_series(df)
    pos = wide.where(wide > 0)
    logs = np.log(pos)
    current = logs[1]
    peak = logs.max(axis=1)
    return (current - peak).where(current.notna())


def _box_touch_trend_slope(df):
    wide = _slot_frame(df, "Touches in box per 90_s<k>")
    if wide is None:
        return _nan_series(df)
    t = {k: -float(k) for k in wide.columns}
    mask = wide.notna().astype(float)
    filled = wide.fillna(0.0)
    n = mask.sum(axis=1)
    St = pd.Series(0.0, index=df.index)
    Sy = pd.Series(0.0, index=df.index)
    Stt = pd.Series(0.0, index=df.index)
    Sty = pd.Series(0.0, index=df.index)
    for k in wide.columns:
        tk = t[k]
        St = St + mask[k] * tk
        Sy = Sy + filled[k]
        Stt = Stt + mask[k] * tk * tk
        Sty = Sty + filled[k] * tk
    denom = n * Stt - St * St
    denom_safe = denom.where(denom > 0)
    slope = (n * Sty - St * Sy) / denom_safe
    return slope.where(n >= 2)


def _injury_longest_spell_share_s1(df):
    max_days = _single_value(df, "inj_max_days_s1")
    out_days = _single_value(df, "inj_days_out_s1")
    if max_days is None or out_days is None:
        return _nan_series(df)
    denom = out_days.where(out_days > 0)
    return (max_days / denom).where(denom.notna())


def _offensive_duel_win_rate_observed_mean(df):
    wide = _slot_frame(df, "Offensive duels won, %_s<k>")
    if wide is None:
        return _nan_series(df)
    return wide.mean(axis=1, skipna=True)


def _chance_entry_accuracy_observed_mean(df):
    wide = _slot_frame(df, "Accurate passes to penalty area, %_s<k>")
    if wide is None:
        return _nan_series(df)
    return wide.mean(axis=1, skipna=True)


def _goals_per90_observed_peak(df):
    wide = _slot_frame(df, "Goals per 90_s<k>")
    if wide is None:
        return _nan_series(df)
    return wide.max(axis=1, skipna=True)


def _goal_conversion_volatility(df):
    wide = _slot_frame(df, "Goal conversion, %_s<k>")
    if wide is None:
        return _nan_series(df)
    count = wide.count(axis=1)
    vol = wide.std(axis=1, ddof=0, skipna=True)
    return vol.where(count >= 2)


def _injury_spell_frequency_observed_mean(df):
    wide = _slot_frame(df, "inj_count_s<k>")
    if wide is None:
        return _nan_series(df)
    return wide.mean(axis=1, skipna=True)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["mv_log_volatility_observed"] = _mv_log_volatility_observed(df)
    out["mv_drawdown_from_observed_peak_log"] = _mv_drawdown_from_observed_peak_log(df)
    out["box_touch_trend_slope"] = _box_touch_trend_slope(df)
    out["injury_longest_spell_share_s1"] = _injury_longest_spell_share_s1(df)
    out["offensive_duel_win_rate_observed_mean"] = _offensive_duel_win_rate_observed_mean(df)
    out["chance_entry_accuracy_observed_mean"] = _chance_entry_accuracy_observed_mean(df)
    out["goals_per90_observed_peak"] = _goals_per90_observed_peak(df)
    out["goal_conversion_volatility"] = _goal_conversion_volatility(df)
    out["injury_spell_frequency_observed_mean"] = _injury_spell_frequency_observed_mean(df)
    return out