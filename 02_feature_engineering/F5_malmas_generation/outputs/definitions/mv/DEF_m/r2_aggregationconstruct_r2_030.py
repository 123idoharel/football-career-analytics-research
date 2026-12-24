def _slot_keys(df, bases):
    keys = set()
    for base in bases:
        prefix = base + "_s"
        for c in df.columns:
            if isinstance(c, str) and c.startswith(prefix):
                suffix = c[len(prefix):]
                if suffix.isdigit():
                    keys.add(int(suffix))
    return sorted(keys)


def _slot_matrix(df, base, ks):
    n = len(df.index)
    M = np.full((n, len(ks)), np.nan, dtype=float)
    for j, k in enumerate(ks):
        col = base + "_s" + str(k)
        if col in df.columns:
            M[:, j] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return M


def _base_present(df, base):
    if base in df.columns:
        return True
    return len(_slot_keys(df, [base])) > 0


def _row_mean(M):
    n = M.shape[0]
    valid = np.isfinite(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def _safe_ratio(num, den):
    out = np.full(num.shape, np.nan)
    ok = np.isfinite(num) & np.isfinite(den) & (den != 0)
    out[ok] = num[ok] / den[ok]
    return out


def _nan_col(n):
    return np.full(n, np.nan)


def _latest_value(df, base):
    if _base_present(df, base) and len(_slot_keys(df, [base])) > 0 and (1 in _slot_keys(df, [base])):
        return _slot_matrix(df, base, [1])[:, 0]
    if base in df.columns:
        return pd.to_numeric(df[base], errors="coerce").to_numpy(dtype=float)
    return None


def derive_features(df):
    n = len(df.index)
    out = {}

    # 1. def_duel_success_density_mean_observed
    name = "def_duel_success_density_mean_observed"
    req = ["Successful defensive actions per 90", "Defensive duels per 90"]
    if all(_base_present(df, b) for b in req):
        ks = _slot_keys(df, req)
        sda = _slot_matrix(df, req[0], ks)
        dd = _slot_matrix(df, req[1], ks)
        ratio = np.full(sda.shape, np.nan)
        ok = np.isfinite(sda) & np.isfinite(dd) & (sda > 0) & (dd > 0)
        ratio[ok] = sda[ok] / dd[ok]
        out[name] = _row_mean(ratio)
    else:
        out[name] = _nan_col(n)

    # 2. def_duel_win_instability_observed
    name = "def_duel_win_instability_observed"
    base = "Defensive duels won, %"
    if _base_present(df, base):
        ks = _slot_keys(df, [base])
        M = _slot_matrix(df, base, ks)
        valid = np.isfinite(M)
        cnt = valid.sum(axis=1)
        mean = _row_mean(M)
        dev2 = np.where(valid, (M - mean[:, None]) ** 2, 0.0)
        var = np.full(n, np.nan)
        ok = cnt >= 2
        var[ok] = dev2.sum(axis=1)[ok] / cnt[ok]
        out[name] = np.sqrt(var)
    else:
        out[name] = _nan_col(n)

    # 3. aerial_duels_won_per90_trend_slope
    name = "aerial_duels_won_per90_trend_slope"
    req = ["Aerial duels per 90", "Aerial duels won, %"]
    if all(_base_present(df, b) for b in req):
        ks = _slot_keys(df, req)
        K = len(ks)
        adp = _slot_matrix(df, req[0], ks)
        adw = _slot_matrix(df, req[1], ks)
        Y = adp * adw / 100.0
        X = np.broadcast_to(-np.asarray(ks, dtype=float)[None, :], (n, K)).copy()
        V = np.isfinite(X) & np.isfinite(Y) & np.isfinite(adp) & np.isfinite(adw)
        Vf = V.astype(float)
        cnt = V.sum(axis=1).astype(float)
        slope = np.full(n, np.nan)
        ok = cnt >= 2
        if K > 0 and ok.any():
            cs = np.where(cnt > 0, cnt, 1.0)
            Y0 = np.where(V, Y, 0.0)
            X0 = np.where(V, X, 0.0)
            mx = (Vf * X0).sum(axis=1) / cs
            my = (Vf * Y0).sum(axis=1) / cs
            dx = np.where(V, X - mx[:, None], 0.0)
            dy = np.where(V, Y - my[:, None], 0.0)
            cov = (dx * dy).sum(axis=1)
            varx = (dx * dx).sum(axis=1)
            good = ok & (varx > 0)
            slope[good] = cov[good] / varx[good]
        out[name] = slope
    else:
        out[name] = _nan_col(n)

    # 4. interception_share_of_successful_def_mean
    name = "interception_share_of_successful_def_mean"
    req = ["Interceptions per 90", "Successful defensive actions per 90"]
    if all(_base_present(df, b) for b in req):
        ks = _slot_keys(df, req)
        ic = _slot_matrix(df, req[0], ks)
        sda = _slot_matrix(df, req[1], ks)
        out[name] = _row_mean(_safe_ratio(ic, sda))
    else:
        out[name] = _nan_col(n)

    # 5. long_ball_share_mean_observed
    name = "long_ball_share_mean_observed"
    req = ["Long passes per 90", "Passes per 90"]
    if all(_base_present(df, b) for b in req):
        ks = _slot_keys(df, req)
        lp = _slot_matrix(df, req[0], ks)
        p = _slot_matrix(df, req[1], ks)
        out[name] = _row_mean(_safe_ratio(lp, p))
    else:
        out[name] = _nan_col(n)

    # 6. competitive_standing_index_s1
    name = "competitive_standing_index_s1"
    ct = _latest_value(df, "club_tier")
    t = _latest_value(df, "tier")
    if ct is not None and t is not None:
        res = 0.5 * (ct - 1) / 3 + 0.5 * (t - 1) / 7
        res = np.where(np.isfinite(ct) & np.isfinite(t), res, np.nan)
        out[name] = res
    else:
        out[name] = _nan_col(n)

    # 7. injury_exposure_loss_ratio_mean_observed
    name = "injury_exposure_loss_ratio_mean_observed"
    req = ["inj_days_out", "minutes"]
    if all(_base_present(df, b) for b in req):
        ks = _slot_keys(df, req)
        inj = _slot_matrix(df, req[0], ks)
        mins = _slot_matrix(df, req[1], ks)
        out[name] = _row_mean(_safe_ratio(inj, mins + inj))
    else:
        out[name] = _nan_col(n)

    # 8. mv_drawdown_from_observed_peak_log
    name = "mv_drawdown_from_observed_peak_log"
    base = "mv_season_end_eur"
    s1 = _latest_value(df, base)
    ks = _slot_keys(df, [base])
    if s1 is not None and len(ks) > 0:
        M = _slot_matrix(df, base, ks)
        Mpos = np.where(np.isfinite(M) & (M > 0), M, -np.inf)
        peak = Mpos.max(axis=1)
        peak = np.where(np.isfinite(peak) & (peak > 0), peak, np.nan)
        res = np.full(n, np.nan)
        ok = np.isfinite(s1) & (s1 > 0) & np.isfinite(peak) & (peak > 0)
        res[ok] = np.log(s1[ok] / peak[ok])
        out[name] = res
    else:
        out[name] = _nan_col(n)

    return pd.DataFrame(out, index=df.index)