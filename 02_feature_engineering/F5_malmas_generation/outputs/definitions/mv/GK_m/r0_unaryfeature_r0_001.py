SLOT_COUNT = 5


def _slot_stem(base):
    if base.endswith("_s1"):
        return base[:-3]
    return base


def _find_slot_columns(df, base):
    stem = _slot_stem(base)
    found = []
    for k in range(1, SLOT_COUNT + 1):
        candidates = [f"{stem}_s{k}", f"{stem} s{k}", f"{stem}s{k}"]
        name = None
        for cand in candidates:
            if cand in df.columns:
                name = cand
                break
        if name is not None:
            found.append((k, name))
    return found


def _slot_matrix(df, base):
    found = _find_slot_columns(df, base)
    if not found:
        return None
    data = {k: pd.to_numeric(df[name], errors="coerce") for k, name in found}
    mat = pd.DataFrame(data, index=df.index)
    return mat[sorted(mat.columns)]


def _mean_observed(df, base):
    mat = _slot_matrix(df, base)
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return mat.mean(axis=1, skipna=True)


def _std_observed(df, base):
    mat = _slot_matrix(df, base)
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return mat.std(axis=1, ddof=1, skipna=True)


def _slope_observed(df, base):
    mat = _slot_matrix(df, base)
    if mat is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    ks = np.array(mat.columns, dtype=float)
    Y = mat.to_numpy(dtype=float)
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    Yz = np.where(M, Y, 0.0)
    t = -ks[np.newaxis, :]
    n = Mf.sum(axis=1)
    St = (Mf * t).sum(axis=1)
    Sy = Yz.sum(axis=1)
    Stt = (Mf * t * t).sum(axis=1)
    Sty = (t * Yz).sum(axis=1)
    denom = n * Stt - St ** 2
    valid = (n >= 2) & (denom != 0)
    denom_safe = np.where(valid, denom, np.nan)
    numer = n * Sty - St * Sy
    slope = numer / denom_safe
    return pd.Series(slope, index=df.index, dtype=float)


def generate_keeper_features(df):
    out = pd.DataFrame(index=df.index)

    out["save_rate_mean_observed"] = _mean_observed(df, "Save rate, %")
    out["save_rate_trend_slope"] = _slope_observed(df, "Save rate, %")
    out["save_rate_volatility"] = _std_observed(df, "Save rate, %")

    out["prevented_goals_mean_observed"] = _mean_observed(df, "Prevented goals per 90")
    out["prevented_goals_trend_slope"] = _slope_observed(df, "Prevented goals per 90")

    out["clean_sheet_rate_mean_observed"] = _mean_observed(df, "clean_sheet_rate_s1")

    out["shots_against_workload_mean_observed"] = _mean_observed(df, "Shots against per 90")

    out["xg_against_mean_observed"] = _mean_observed(df, "xG against per 90_s1")

    out["long_pass_length_trend_slope"] = _slope_observed(df, "Average long pass length, m")

    out["long_pass_accuracy_mean_observed"] = _mean_observed(df, "Accurate long passes, %")

    out["exits_mean_observed"] = _mean_observed(df, "Exits per 90")

    out["injury_days_out_mean_observed"] = _mean_observed(df, "inj_days_out_s1")

    return out