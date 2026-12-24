_SLOTS = [1, 2, 3, 4, 5]


def _slot_columns(base):
    return [f"{base}_s{k}" for k in _SLOTS]


def _get_matrix(df, base):
    cols = _slot_columns(base)
    if not all(c in df.columns for c in cols):
        return None
    return df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)


def _nan_out(df):
    return np.full(len(df), np.nan, dtype=float)


def _progressive_volume_accuracy(df):
    P = _get_matrix(df, "Progressive passes per 90")
    A = _get_matrix(df, "Accurate progressive passes, %")
    if P is None or A is None:
        return _nan_out(df)
    valid = ~np.isnan(P) & ~np.isnan(A)
    prod = np.where(valid, P * A / 100.0, 0.0)
    cnt = valid.sum(axis=1)
    cnt_safe = np.maximum(cnt, 1)
    return np.where(cnt >= 1, prod.sum(axis=1) / cnt_safe, np.nan)


def _xa_to_key_pass_ratio(df):
    X = _get_matrix(df, "xA per 90")
    K = _get_matrix(df, "Key passes per 90")
    if X is None or K is None:
        return _nan_out(df)
    valid = ~np.isnan(X) & ~np.isnan(K)
    cnt = valid.sum(axis=1)
    sx = np.where(valid, X, 0.0).sum(axis=1)
    sk = np.where(valid, K, 0.0).sum(axis=1)
    ok = (cnt >= 1) & (sk != 0)
    sk_safe = np.where(sk == 0, 1.0, sk)
    return np.where(ok, sx / sk_safe, np.nan)


def _box_involvement_trend(df):
    Pp = _get_matrix(df, "Passes to penalty area per 90")
    Tt = _get_matrix(df, "Touches in box per 90")
    if Pp is None or Tt is None:
        return _nan_out(df)
    valid = ~np.isnan(Pp) & ~np.isnan(Tt)
    y = np.where(valid, Pp + Tt, 0.0)
    t = -np.array(_SLOTS, dtype=float)[None, :]
    t = np.broadcast_to(t, y.shape)
    vf = valid.astype(float)
    n = vf.sum(axis=1)
    n_safe = np.maximum(n, 1.0)
    tm = (vf * t).sum(axis=1) / n_safe
    ym = (vf * y).sum(axis=1) / n_safe
    dt = np.where(valid, t - tm[:, None], 0.0)
    dy = np.where(valid, y - ym[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    ok = (n >= 2) & (var > 0)
    var_safe = np.where(var > 0, var, 1.0)
    return np.where(ok, cov / var_safe, np.nan)


def _defensive_work_consistency(df):
    D = _get_matrix(df, "Defensive duels won, %")
    I = _get_matrix(df, "Interceptions per 90")
    if D is None or I is None:
        return _nan_out(df)
    valid = ~np.isnan(D) & ~np.isnan(I)
    vf = valid.astype(float)
    n = vf.sum(axis=1)
    n_safe = np.maximum(n, 1.0)
    d = np.where(valid, D, 0.0)
    mean = d.sum(axis=1) / n_safe
    dev = np.where(valid, D - mean[:, None], 0.0)
    var0 = (dev * dev).sum(axis=1) / n_safe
    std = np.sqrt(var0)
    mean_safe = np.where(mean > 0, mean, 1.0)
    ok = (n >= 2) & (mean > 0)
    return np.where(ok, std / mean_safe, np.nan)


def derive_midfielder_features(df):
    out = pd.DataFrame(index=df.index)
    out["progressive_pass_volume_accuracy_product_observed_mean"] = _progressive_volume_accuracy(df)
    out["xA_to_key_pass_ratio_observed"] = _xa_to_key_pass_ratio(df)
    out["box_involvement_trend_observed"] = _box_involvement_trend(df)
    out["defensive_work_consistency_observed"] = _defensive_work_consistency(df)
    return out