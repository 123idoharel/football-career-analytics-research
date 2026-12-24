def _slot_map(df, base):
    prefix = base + "_s"
    found = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                found[int(suffix)] = c
    return found


def _base_present(df, base):
    return (base in df.columns) or (len(_slot_map(df, base)) > 0)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _slot(df, base, k):
    smap = _slot_map(df, base)
    if k in smap:
        return _num(df, smap[k])
    return np.full(len(df), np.nan)


def _col(df, name):
    if name in df.columns:
        return _num(df, name)
    return np.full(len(df), np.nan)


def _slot_keys(df, bases):
    keys = set()
    for b in bases:
        keys.update(_slot_map(df, b).keys())
    return sorted(keys)


def _ok(*arrs):
    out = np.ones(len(arrs[0]), dtype=bool)
    for a in arrs:
        out &= np.isfinite(a)
    return out


def _masked_mean(vals, masks, n):
    total = np.zeros(n)
    cnt = np.zeros(n)
    for v, m in zip(vals, masks):
        total += np.where(m, v, 0.0)
        cnt += m
    out = np.full(n, np.nan)
    ok = cnt > 0
    out[ok] = total[ok] / cnt[ok]
    return out


def _weighted_mean(vals, weights, masks, n):
    num = np.zeros(n)
    den = np.zeros(n)
    for v, w, m in zip(vals, weights, masks):
        num += np.where(m, v * w, 0.0)
        den += np.where(m, w, 0.0)
    out = np.full(n, np.nan)
    ok = den > 0
    out[ok] = num[ok] / den[ok]
    return out


def compute_derived_features(df):
    n = len(df)
    feats = {}

    # interception_per_won_duel_style
    I_b = "Interceptions per 90"
    D_b = "Defensive duels per 90"
    W_b = "Defensive duels won, %"
    if all(_base_present(df, b) for b in (I_b, D_b, W_b)):
        vals, wts, masks = [], [], []
        for k in _slot_keys(df, [I_b, D_b, W_b]):
            I = _slot(df, I_b, k)
            D = _slot(df, D_b, k)
            W = _slot(df, W_b, k)
            base_ok = _ok(I, D, W)
            denom = np.where(base_ok, D * W / 100.0, 0.0)
            m = base_ok & (denom > 0)
            safe_den = np.where(m, denom, 1.0)
            value = np.where(m, I, 0.0) / safe_den
            vals.append(value)
            wts.append(np.where(m, D, 0.0))
            masks.append(m)
        feats["interception_per_won_duel_style"] = (
            _weighted_mean(vals, wts, masks, n) if masks else np.full(n, np.nan)
        )
    else:
        feats["interception_per_won_duel_style"] = np.full(n, np.nan)

    # defensive_to_progressive_role_balance
    S = _slot(df, "Successful defensive actions per 90", 1)
    P = _slot(df, "Progressive passes per 90", 1)
    m = _ok(S, P) & (S >= 0) & (P >= 0)
    Ss = np.where(m, S, 0.0)
    Ps = np.where(m, P, 0.0)
    feats["defensive_to_progressive_role_balance"] = np.where(
        m, np.log((Ss + 1.0) / (Ps + 1.0)), np.nan
    )

    # finishing_overperformance_history
    G_b, X_b = "Goals per 90", "xG per 90"
    vals, masks = [], []
    for k in _slot_keys(df, [G_b, X_b]):
        G = _slot(df, G_b, k)
        X = _slot(df, X_b, k)
        m = _ok(G, X)
        vals.append(np.where(m, G, 0.0) - np.where(m, X, 0.0))
        masks.append(m)
    feats["finishing_overperformance_history"] = (
        _masked_mean(vals, masks, n) if masks else np.full(n, np.nan)
    )

    # accurate_long_ball_share_of_play
    L = _slot(df, "Long passes per 90", 1)
    A = _slot(df, "Accurate long passes, %", 1)
    Pa = _slot(df, "Passes per 90", 1)
    m = _ok(L, A, Pa) & (Pa > 0)
    Pa_safe = np.where(m, Pa, 1.0)
    feats["accurate_long_ball_share_of_play"] = np.where(
        m, L * A / 100.0 / Pa_safe, np.nan
    )

    # chance_creation_at_destination_standing
    xA1 = _slot(df, "xA per 90", 1)
    ct = _col(df, "club_tier_d")
    feats["chance_creation_at_destination_standing"] = xA1 * (5.0 - ct)

    # box_touch_to_on_target_conversion
    T = _slot(df, "Touches in box per 90", 1)
    Sot = _slot(df, "Shots on target, %", 1)
    Sh = _slot(df, "Shots per 90", 1)
    denom = Sh + 1.0
    m = _ok(T, Sot, Sh) & (denom != 0)
    den_safe = np.where(m, denom, 1.0)
    feats["box_touch_to_on_target_conversion"] = np.where(
        m,
        np.where(m, T, 0.0) * (np.where(m, Sot, 0.0) / 100.0)
        * (np.where(m, Sh, 0.0) / den_safe),
        np.nan,
    )

    # attacking_1v1_wins_per_90
    od_b, ow_b = "Offensive duels per 90", "Offensive duels won, %"
    dr_b, ds_b = "Dribbles per 90", "Successful dribbles, %"
    if all(_base_present(df, b) for b in (od_b, ow_b, dr_b, ds_b)):
        vals, masks = [], []
        for k in _slot_keys(df, [od_b, ow_b, dr_b, ds_b]):
            od = _slot(df, od_b, k)
            ow = _slot(df, ow_b, k)
            dr = _slot(df, dr_b, k)
            ds = _slot(df, ds_b, k)
            m = _ok(od, ow, dr, ds)
            t1 = np.where(m, od, 0.0) * np.where(m, ow, 0.0) / 100.0
            t2 = np.where(m, dr, 0.0) * np.where(m, ds, 0.0) / 100.0
            vals.append(t1 + t2)
            masks.append(m)
        feats["attacking_1v1_wins_per_90"] = (
            _masked_mean(vals, masks, n) if masks else np.full(n, np.nan)
        )
    else:
        feats["attacking_1v1_wins_per_90"] = np.full(n, np.nan)

    # injury_burden_per_1000_minutes_at_age
    inj_b, min_b, age_b = "inj_days_out", "minutes", "age"
    if all(_base_present(df, b) for b in (inj_b, min_b, age_b)):
        vals, masks = [], []
        for k in _slot_keys(df, [inj_b, min_b, age_b]):
            inj = _slot(df, inj_b, k)
            mins = _slot(df, min_b, k)
            age_k = _slot(df, age_b, k)
            m = _ok(inj, mins, age_k) & (mins > 0)
            mins_safe = np.where(m, mins, 1.0)
            rate = np.where(m, inj, 0.0) / mins_safe * 1000.0
            vals.append(rate)
            masks.append(m)
        rate_mean = _masked_mean(vals, masks, n) if masks else np.full(n, np.nan)
        age1 = _slot(df, age_b, 1)
        feats["injury_burden_per_1000_minutes_at_age"] = rate_mean * age1 / 30.0
    else:
        feats["injury_burden_per_1000_minutes_at_age"] = np.full(n, np.nan)

    # step_up_or_down_weighted_by_age
    td = _col(df, "tier_d")
    ts1 = _col(df, "tier_s1")
    age1 = _slot(df, "age", 1)
    feats["step_up_or_down_weighted_by_age"] = (td - ts1) * age1 / 30.0

    # final_third_pass_volume_times_accuracy_by_length
    FP_b = "Passes to final third per 90"
    FA_b = "Accurate passes to final third, %"
    AL_b = "Average pass length, m"
    if all(_base_present(df, b) for b in (FP_b, FA_b, AL_b)):
        vals, masks = [], []
        for k in _slot_keys(df, [FP_b, FA_b, AL_b]):
            fp = _slot(df, FP_b, k)
            fa = _slot(df, FA_b, k)
            al = _slot(df, AL_b, k)
            m = _ok(fp, fa, al) & (al > 0)
            al_safe = np.where(m, al, 1.0)
            vals.append(np.where(m, fp, 0.0) * np.where(m, fa, 0.0) / 100.0 / al_safe)
            masks.append(m)
        feats["final_third_pass_volume_times_accuracy_by_length"] = (
            _masked_mean(vals, masks, n) if masks else np.full(n, np.nan)
        )
    else:
        feats["final_third_pass_volume_times_accuracy_by_length"] = np.full(n, np.nan)

    return pd.DataFrame(feats, index=df.index)