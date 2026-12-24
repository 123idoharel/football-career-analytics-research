SLOTS = [1, 2, 3, 4, 5]


def _slot_cols(df, base):
    """Return {slot: column_name} for slot columns of `base` that exist in df."""
    found = {}
    for k in SLOTS:
        name = f"{base}_s{k}"
        if name in df.columns:
            found[k] = name
    return found


def _slot_matrix(df, base):
    """Numeric matrix (rows x slots) with NaN for absent slots; None if no slot exists."""
    found = _slot_cols(df, base)
    if not found:
        return None
    cols = {}
    for k in SLOTS:
        if k in found:
            cols[k] = pd.to_numeric(df[found[k]], errors="coerce")
        else:
            cols[k] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(cols, index=df.index)


def _avail_matrix(df):
    out = {}
    for k in SLOTS:
        name = f"avail_s{k}"
        if name in df.columns:
            out[k] = df[name].fillna(False).astype(bool)
        else:
            out[k] = pd.Series(True, index=df.index)
    return pd.DataFrame(out, index=df.index)


def _slope_on_time(values):
    x_all = np.array([-k for k in SLOTS], dtype=float)
    result = pd.Series(np.nan, index=values.index, dtype="float64")
    v = values.to_numpy(dtype=float)
    for i in range(v.shape[0]):
        row = v[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            x = x_all[mask]
            if np.unique(x).size >= 2:
                result.iat[i] = np.polyfit(x, row[mask], 1)[0]
    return result


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. progressive_passes_volume_quality_mean
    pp = _slot_matrix(df, "Progressive passes per 90")
    acc = _slot_matrix(df, "Accurate progressive passes, %")
    if pp is not None and acc is not None:
        valid = pp.notna() & acc.notna()
        prod = (pp * acc / 100.0).where(valid)
        out["progressive_passes_volume_quality_mean"] = prod.mean(axis=1, skipna=True)
    else:
        out["progressive_passes_volume_quality_mean"] = np.nan

    # 2. goals_per90_volatility_obs
    g = _slot_matrix(df, "Goals per 90")
    if g is not None:
        av = _avail_matrix(df)
        g_obs = g.where(g.notna() & av)
        cnt = g_obs.notna().sum(axis=1)
        std = g_obs.std(axis=1, ddof=0, skipna=True)
        out["goals_per90_volatility_obs"] = std.where(cnt >= 2)
    else:
        out["goals_per90_volatility_obs"] = np.nan

    # 3. xg_per90_recent_vs_history_gap
    xg = _slot_matrix(df, "xG per 90")
    if xg is not None:
        s1 = xg[1]
        hist = xg[[2, 3, 4, 5]]
        hist_mean = hist.mean(axis=1, skipna=True)
        hist_cnt = hist.notna().sum(axis=1)
        gap = s1 - hist_mean
        out["xg_per90_recent_vs_history_gap"] = gap.where(s1.notna() & (hist_cnt >= 1))
    else:
        out["xg_per90_recent_vs_history_gap"] = np.nan

    # 4. xg_per90_shot_quality_proxy
    sh = _slot_matrix(df, "Shots per 90")
    if xg is not None and sh is not None:
        both = xg.notna() & sh.notna()
        xg_mean = xg.where(both).mean(axis=1, skipna=True)
        sh_mean = sh.where(both).mean(axis=1, skipna=True)
        ratio = xg_mean / sh_mean.replace(0, np.nan)
        out["xg_per90_shot_quality_proxy"] = ratio.where(both.any(axis=1))
    else:
        out["xg_per90_shot_quality_proxy"] = np.nan

    # 5. offensive_duel_win_pct_trend_obs
    od = _slot_matrix(df, "Offensive duels won, %")
    if od is not None:
        out["offensive_duel_win_pct_trend_obs"] = _slope_on_time(od)
    else:
        out["offensive_duel_win_pct_trend_obs"] = np.nan

    # 6. box_touch_per90_trend_obs
    tb = _slot_matrix(df, "Touches in box per 90")
    if tb is not None:
        out["box_touch_per90_trend_obs"] = _slope_on_time(tb)
    else:
        out["box_touch_per90_trend_obs"] = np.nan

    # 7. successful_dribbles_per90_mean
    dr = _slot_matrix(df, "Dribbles per 90")
    sd = _slot_matrix(df, "Successful dribbles, %")
    if dr is not None and sd is not None:
        valid = dr.notna() & sd.notna()
        prod = (dr * sd / 100.0).where(valid)
        out["successful_dribbles_per90_mean"] = prod.mean(axis=1, skipna=True)
    else:
        out["successful_dribbles_per90_mean"] = np.nan

    # 8. division_step_at_move
    if "tier_d" in df.columns and "tier_s1" in df.columns:
        td = pd.to_numeric(df["tier_d"], errors="coerce")
        ts1 = pd.to_numeric(df["tier_s1"], errors="coerce")
        out["division_step_at_move"] = (td - ts1).where(td.notna() & ts1.notna())
    else:
        out["division_step_at_move"] = np.nan

    return out