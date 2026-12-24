SLOTS = [1, 2, 3, 4, 5]


def _norm(s):
    return str(s).lower()


def _find_slot_cols(df, must, exclude=()):
    """Return {slot: column} for columns named '<...>_s<k>' whose lowercase name
    contains every keyword in `must` and none in `exclude`."""
    found = {}
    for c in df.columns:
        name = _norm(c)
        for k in SLOTS:
            suffix = f"_s{k}"
            if name.endswith(suffix):
                if all(m in name for m in must) and not any(e in name for e in exclude):
                    if k not in found:
                        found[k] = c
    return found


def _slot_matrix(df, must, exclude=()):
    """Numeric matrix (rows x slots 1..5) with NaN for absent slots; None if no slot found."""
    found = _find_slot_cols(df, must, exclude)
    if not found:
        return None
    cols = {}
    for k in SLOTS:
        if k in found:
            cols[k] = pd.to_numeric(df[found[k]], errors="coerce").astype("float64")
        else:
            cols[k] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(cols, index=df.index)


def _avail_matrix(df):
    found = _find_slot_cols(df, ("avail",))
    out = {}
    for k in SLOTS:
        if k in found:
            out[k] = df[found[k]].fillna(False).astype(bool)
        else:
            out[k] = pd.Series(True, index=df.index)
    return pd.DataFrame(out, index=df.index)


def _single_col(df, must, suffix):
    """Find a plain (non-slot) column containing all keywords and ending with suffix."""
    for c in df.columns:
        name = _norm(c)
        if name.endswith(suffix) and all(m in name for m in must):
            return c
    return None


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
    pp = _slot_matrix(df, ("progressive", "per 90"), exclude=("accurate",))
    acc = _slot_matrix(df, ("accurate", "progressive"))
    if pp is not None and acc is not None:
        valid = pp.notna() & acc.notna()
        prod = (pp * acc / 100.0).where(valid)
        out["progressive_passes_volume_quality_mean"] = prod.mean(axis=1, skipna=True)
    else:
        out["progressive_passes_volume_quality_mean"] = np.nan

    # 2. goals_per90_volatility_obs
    g = _slot_matrix(df, ("goals", "per 90"))
    if g is not None:
        av = _avail_matrix(df)
        g_obs = g.where(g.notna() & av)
        cnt = g_obs.notna().sum(axis=1)
        std = g_obs.std(axis=1, ddof=0, skipna=True)
        out["goals_per90_volatility_obs"] = std.where(cnt >= 2)
    else:
        out["goals_per90_volatility_obs"] = np.nan

    # 3. xg_per90_recent_vs_history_gap
    xg = _slot_matrix(df, ("xg", "per 90"))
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
    sh = _slot_matrix(df, ("shots", "per 90"))
    if xg is not None and sh is not None:
        both = xg.notna() & sh.notna()
        xg_mean = xg.where(both).mean(axis=1, skipna=True)
        sh_mean = sh.where(both).mean(axis=1, skipna=True)
        ratio = xg_mean / sh_mean.replace(0, np.nan)
        out["xg_per90_shot_quality_proxy"] = ratio.where(both.any(axis=1))
    else:
        out["xg_per90_shot_quality_proxy"] = np.nan

    # 5. offensive_duel_win_pct_trend_obs
    od = _slot_matrix(df, ("offensive", "duel"))
    if od is not None:
        out["offensive_duel_win_pct_trend_obs"] = _slope_on_time(od)
    else:
        out["offensive_duel_win_pct_trend_obs"] = np.nan

    # 6. box_touch_per90_trend_obs
    tb = _slot_matrix(df, ("touches", "box"))
    if tb is not None:
        out["box_touch_per90_trend_obs"] = _slope_on_time(tb)
    else:
        out["box_touch_per90_trend_obs"] = np.nan

    # 7. successful_dribbles_per90_mean
    dr = _slot_matrix(df, ("dribble", "per 90"), exclude=("success",))
    sd = _slot_matrix(df, ("success", "dribble"))
    if dr is not None and sd is not None:
        valid = dr.notna() & sd.notna()
        prod = (dr * sd / 100.0).where(valid)
        out["successful_dribbles_per90_mean"] = prod.mean(axis=1, skipna=True)
    else:
        out["successful_dribbles_per90_mean"] = np.nan

    # 8. division_step_at_move
    col_d = _single_col(df, ("tier",), "_d")
    col_s1 = _single_col(df, ("tier",), "_s1")
    if col_d is not None and col_s1 is not None:
        td = pd.to_numeric(df[col_d], errors="coerce").astype("float64")
        ts1 = pd.to_numeric(df[col_s1], errors="coerce").astype("float64")
        out["division_step_at_move"] = (td - ts1).where(td.notna() & ts1.notna())
    else:
        out["division_step_at_move"] = np.nan

    return out