SLOTS = [1, 2, 3, 4, 5]


def _num_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_matrix(df, base, slots=SLOTS):
    cols = {}
    for k in slots:
        cols[k] = _num_col(df, f"{base}_s{k}")
    return pd.DataFrame(cols, index=df.index)


def _avail_matrix(df, slots=SLOTS):
    out = {}
    for k in slots:
        col = f"avail_s{k}"
        if col in df.columns:
            out[k] = df[col].fillna(False).astype(bool)
        else:
            out[k] = pd.Series(True, index=df.index)
    return pd.DataFrame(out, index=df.index)


def _slope_on_time(values, slots):
    x_all = np.array([-k for k in slots], dtype=float)
    result = pd.Series(np.nan, index=values.index, dtype="float64")
    v = values.to_numpy(dtype=float)
    for i in range(v.shape[0]):
        row = v[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            x = x_all[mask]
            y = row[mask]
            if np.unique(x).size >= 2:
                result.iat[i] = np.polyfit(x, y, 1)[0]
    return result


def build_derived_features(df):
    required = {
        "Progressive passes per 90",
        "Accurate progressive passes, %",
        "Goals per 90",
        "xG per 90",
        "Shots per 90",
        "Offensive duels won, %",
        "Touches in box per 90",
        "Dribbles per 90",
        "Successful dribbles, %",
        "tier_d",
        "tier_s1",
    }
    # Column existence is checked per slot inside helpers; the base names
    # themselves are checked here so missing bases yield NaN outputs cleanly.
    present_bases = set()
    for base in required:
        if any(c.startswith(f"{base}_s") for c in df.columns) or base in df.columns:
            present_bases.add(base)

    out = pd.DataFrame(index=df.index)

    # 1. progressive_passes_volume_quality_mean
    if "Progressive passes per 90" in present_bases and "Accurate progressive passes, %" in present_bases:
        pp = _slot_matrix(df, "Progressive passes per 90")
        acc = _slot_matrix(df, "Accurate progressive passes, %")
        prod = pp * acc / 100.0
        valid = pp.notna() & acc.notna()
        vals = prod.where(valid)
        out["progressive_passes_volume_quality_mean"] = vals.mean(axis=1, skipna=True)
    else:
        out["progressive_passes_volume_quality_mean"] = np.nan

    # 2. goals_per90_volatility_obs
    if "Goals per 90" in present_bases:
        g = _slot_matrix(df, "Goals per 90")
        av = _avail_matrix(df)
        g_obs = g.where(g.notna() & av)
        cnt = g_obs.notna().sum(axis=1)
        std = g_obs.std(axis=1, ddof=0, skipna=True)
        out["goals_per90_volatility_obs"] = std.where(cnt >= 2)
    else:
        out["goals_per90_volatility_obs"] = np.nan

    # 3 & 4. xG features
    if "xG per 90" in present_bases:
        xg = _slot_matrix(df, "xG per 90")
        s1 = xg[1]
        hist = xg[[2, 3, 4, 5]]
        hist_mean = hist.mean(axis=1, skipna=True)
        hist_cnt = hist.notna().sum(axis=1)
        gap = s1 - hist_mean
        out["xg_per90_recent_vs_history_gap"] = gap.where(s1.notna() & (hist_cnt >= 1))
    else:
        out["xg_per90_recent_vs_history_gap"] = np.nan

    if "xG per 90" in present_bases and "Shots per 90" in present_bases:
        xg = _slot_matrix(df, "xG per 90")
        sh = _slot_matrix(df, "Shots per 90")
        both = xg.notna() & sh.notna()
        xg_obs = xg.where(both)
        sh_obs = sh.where(both)
        xg_mean = xg_obs.mean(axis=1, skipna=True)
        sh_mean = sh_obs.mean(axis=1, skipna=True)
        ratio = xg_mean / sh_mean.replace(0, np.nan)
        out["xg_per90_shot_quality_proxy"] = ratio.where(both.any(axis=1))
    else:
        out["xg_per90_shot_quality_proxy"] = np.nan

    # 5. offensive_duel_win_pct_trend_obs
    if "Offensive duels won, %" in present_bases:
        od = _slot_matrix(df, "Offensive duels won, %")
        out["offensive_duel_win_pct_trend_obs"] = _slope_on_time(od, SLOTS)
    else:
        out["offensive_duel_win_pct_trend_obs"] = np.nan

    # 6. box_touch_per90_trend_obs
    if "Touches in box per 90" in present_bases:
        tb = _slot_matrix(df, "Touches in box per 90")
        out["box_touch_per90_trend_obs"] = _slope_on_time(tb, SLOTS)
    else:
        out["box_touch_per90_trend_obs"] = np.nan

    # 7. successful_dribbles_per90_mean
    if "Dribbles per 90" in present_bases and "Successful dribbles, %" in present_bases:
        dr = _slot_matrix(df, "Dribbles per 90")
        sd = _slot_matrix(df, "Successful dribbles, %")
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