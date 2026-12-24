def _alnum(s):
    return "".join(ch for ch in str(s).lower() if ch.isalnum())


def _slot_groups(df):
    groups = {}
    for c in df.columns:
        name = str(c)
        if "_s" in name:
            base, suf = name.rsplit("_s", 1)
            if suf.isdigit():
                k = int(suf)
                if 1 <= k <= 5:
                    groups.setdefault(_alnum(base), {})[k] = c
    return groups


def _pick(keys, must, exclude=()):
    for key in keys:
        if all(m in key for m in must) and not any(e in key for e in exclude):
            return key
    return None


def _slot_matrix_for(df, groups, key):
    n = len(df)
    slots = groups.get(key, {}) if key is not None else {}
    cols = []
    for k in range(1, 6):
        c = slots.get(k)
        if c is not None:
            cols.append(pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(n, np.nan))
    return np.column_stack(cols)


def _single_by_alnum(df, exact):
    n = len(df)
    for c in df.columns:
        if _alnum(c) == exact:
            return pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
    return np.full(n, np.nan)


def _row_mean(M):
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    denom = np.where(cnt > 0, cnt, 1)
    return np.where(cnt > 0, total / denom, np.nan)


def _row_slope(M):
    t_all = -np.arange(1, 6, dtype=float)
    out = np.full(M.shape[0], np.nan)
    for i in range(M.shape[0]):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(t_all[m], row[m], 1)[0]
    return out


def _product_mean_M(A, B):
    prod = np.where(~np.isnan(A) & ~np.isnan(B), A * B / 100.0, np.nan)
    return _row_mean(prod)


def _clean(arr):
    arr = np.asarray(arr, dtype=float).copy()
    arr[~np.isfinite(arr)] = np.nan
    return arr


def _create_derived_features(df):
    n = len(df)
    groups = _slot_groups(df)
    keys = list(groups.keys())

    def M(must, exclude=()):
        key = _pick(keys, must, exclude)
        return _slot_matrix_for(df, groups, key)

    result = {}

    prog_pp = M(["progressivepassesper90"], ["accurate"])
    prog_acc = M(["accurateprogressivepasses"])
    result["progressive_passes_quality_weighted_mean"] = _product_mean_M(prog_pp, prog_acc)

    xg = M(["xgper90"])
    result["xg90_recent_minus_history_mean"] = xg[:, 0] - _row_mean(xg[:, 1:])
    result["xg90_trend_slope_recency_obs"] = _row_slope(xg)

    result["offensive_duel_win_trend_slope"] = _row_slope(M(["offensiveduelswon"]))

    G = M(["goalsper90"], ["penalty"])
    S = M(["shotsper90"])
    valid = ~np.isnan(G) & ~np.isnan(S) & (S > 0)
    safe_S = np.where(valid, S, 1.0)
    ratio = np.where(valid, G / safe_S, np.nan)
    result["shot_to_goal_efficiency_mean"] = _row_mean(ratio)

    result["box_touch_trend_slope"] = _row_slope(M(["touchesinboxper90"]))

    aer_pp = M(["aerialduelsper90"])
    aer_won = M(["aerialduelswon"])
    result["aerial_duels_won_per90_mean"] = _product_mean_M(aer_pp, aer_won)

    NP = M(["nonpenaltygoalsper90"])
    valid = ~np.isnan(NP)
    cnt = valid.sum(axis=1)
    mean = _row_mean(NP)
    centered = np.where(valid, NP - np.where(np.isnan(mean), 0.0, mean)[:, None], 0.0)
    var = (centered ** 2).sum(axis=1) / np.where(cnt >= 2, cnt - 1, 1)
    sd = np.sqrt(var)
    ok = (cnt >= 2) & (mean > 0)
    safe_mean = np.where(ok, mean, 1.0)
    result["non_penalty_goals_cv"] = np.where(ok, sd / safe_mean, np.nan)

    xg1 = xg[:, 0]
    xa1 = M(["xaper90"])[:, 0]
    tier_s1 = M(["tier"])[:, 0]
    tier_d = _single_by_alnum(df, "tierd")
    ok = ~np.isnan(xg1) & ~np.isnan(xa1) & ~np.isnan(tier_s1) & ~np.isnan(tier_d) & (tier_d != 0)
    safe_tier_d = np.where(ok, tier_d, 1.0)
    result["tier_step_adjusted_xg_output"] = np.where(
        ok, (xg1 + xa1) * (tier_s1 / safe_tier_d), np.nan
    )

    pen_pp = M(["passestopenaltyareaper90"], ["accurate"])
    pen_acc = M(["accuratepassestopenaltyarea"])
    result["completed_box_passes_per90_mean"] = _product_mean_M(pen_pp, pen_acc)

    drib_pp = M(["dribblesper90"], ["successful"])
    drib_pct = M(["successfuldribbles"])
    result["successful_dribbles_per90_mean"] = _product_mean_M(drib_pp, drib_pct)

    return pd.DataFrame(
        {k: _clean(v) for k, v in result.items()},
        index=df.index,
    )


def derive_features(df):
    return _create_derived_features(df)