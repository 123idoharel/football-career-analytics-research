def _slot_map(df, template):
    if "<k>" not in template:
        return {}
    prefix, suffix = template.split("<k>", 1)
    found = {}
    for col in df.columns:
        if not isinstance(col, str):
            continue
        if len(col) < len(prefix) + len(suffix):
            continue
        if not (col.startswith(prefix) and col.endswith(suffix)):
            continue
        mid = col[len(prefix):len(col) - len(suffix)]
        if mid.isdigit():
            found[int(mid)] = col
    return dict(sorted(found.items()))


def _slot_matrix(df, template):
    mapping = _slot_map(df, template)
    if not mapping:
        return pd.DataFrame(index=df.index)
    ks = list(mapping.keys())
    mat = df[[mapping[k] for k in ks]].apply(pd.to_numeric, errors="coerce")
    mat.columns = ks
    return mat


def _empty(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _value_at_extreme(mat, newest=False):
    # Returns value at largest observed k (newest=True) or smallest observed k (oldest).
    if mat.shape[1] == 0:
        return pd.Series(np.nan, index=mat.index, dtype=float)
    vals = mat.to_numpy(dtype=float)
    obs = ~np.isnan(vals)
    pos = np.arange(vals.shape[1])
    if newest:
        idx = np.where(obs, pos, -1).max(axis=1)
    else:
        idx = np.where(obs, pos, vals.shape[1]).min(axis=1)
        idx = np.where(idx == vals.shape[1], -1, idx)
    out = np.full(vals.shape[0], np.nan)
    valid = idx >= 0
    rows = np.arange(vals.shape[0])
    out[valid] = vals[rows[valid], idx[valid]]
    return pd.Series(out, index=mat.index, dtype=float)


def _mean_ratio(num_mat, den_mat):
    if num_mat.shape[1] == 0 or den_mat.shape[1] == 0:
        return None
    cols = [c for c in num_mat.columns if c in den_mat.columns]
    if not cols:
        return None
    num = num_mat[cols]
    den = den_mat[cols].replace(0, np.nan)
    return (num / den).mean(axis=1, skipna=True)


def _pooled_ratio(num_mat, den_mat):
    if num_mat.shape[1] == 0 or den_mat.shape[1] == 0:
        return None
    cols = [c for c in num_mat.columns if c in den_mat.columns]
    if not cols:
        return None
    num = num_mat[cols]
    den = den_mat[cols]
    mask = num.notna() & den.notna()
    n_sum = num.where(mask).sum(axis=1, min_count=1)
    d_sum = den.where(mask).sum(axis=1, min_count=1)
    d_sum = d_sum.replace(0, np.nan)
    return n_sum / d_sum


def _mean_of(mat):
    if mat.shape[1] == 0:
        return None
    return mat.mean(axis=1, skipna=True)


def create_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. assists_over_xA_observed
    assists = _slot_matrix(df, "Assists per 90_s<k>")
    xa = _slot_matrix(df, "xA per 90_s<k>")
    res = _pooled_ratio(assists, xa)
    out["assists_over_xA_observed"] = res if res is not None else _empty(df)

    # 2. club_tier_step_from_oldest_observed
    tier = _slot_matrix(df, "club_tier_s<k>")
    if tier.shape[1] == 0 or 1 not in tier.columns:
        out["club_tier_step_from_oldest_observed"] = _empty(df)
    else:
        count = tier.notna().sum(axis=1)
        oldest = _value_at_extreme(tier, newest=False)
        step = tier[1] - oldest
        out["club_tier_step_from_oldest_observed"] = step.where(count >= 2)

    # 3. volume_weighted_dribble_success_observed
    dribbles = _slot_matrix(df, "Dribbles per 90_s<k>")
    succ = _slot_matrix(df, "Successful dribbles, %_s<k>")
    if dribbles.shape[1] == 0 or succ.shape[1] == 0:
        out["volume_weighted_dribble_success_observed"] = _empty(df)
    else:
        cols = [c for c in dribbles.columns if c in succ.columns]
        if not cols:
            out["volume_weighted_dribble_success_observed"] = _empty(df)
        else:
            d = dribbles[cols]
            s = succ[cols]
            mask = d.notna() & s.notna()
            num = (d * s).where(mask).sum(axis=1, min_count=1)
            den = d.where(mask).sum(axis=1, min_count=1)
            den = den.replace(0, np.nan)
            out["volume_weighted_dribble_success_observed"] = num / den

    # 4. final_third_pass_share_observed
    ft = _slot_matrix(df, "Passes to final third per 90_s<k>")
    passes = _slot_matrix(df, "Passes per 90_s<k>")
    res = _mean_ratio(ft, passes)
    out["final_third_pass_share_observed"] = res if res is not None else _empty(df)

    # 5. box_touches_per90_observed_mean
    box = _slot_matrix(df, "Touches in box per 90_s<k>")
    res = _mean_of(box)
    out["box_touches_per90_observed_mean"] = res if res is not None else _empty(df)

    # 6. goal_contributions_per90_observed_mean
    goals = _slot_matrix(df, "Goals per 90_s<k>")
    cols = [c for c in goals.columns if c in assists.columns]
    if cols:
        contrib = goals[cols] + assists[cols]
        out["goal_contributions_per90_observed_mean"] = _mean_of(contrib)
    else:
        out["goal_contributions_per90_observed_mean"] = _empty(df)

    # 7. attacking_actions_per90_change_from_oldest
    att = _slot_matrix(df, "Successful attacking actions per 90_s<k>")
    if att.shape[1] == 0 or 1 not in att.columns:
        out["attacking_actions_per90_change_from_oldest"] = _empty(df)
    else:
        count = att.notna().sum(axis=1)
        oldest = _value_at_extreme(att, newest=False)
        change = att[1] - oldest
        out["attacking_actions_per90_change_from_oldest"] = change.where(count >= 2)

    # 8. interceptions_per90_observed_mean
    inter = _slot_matrix(df, "Interceptions per 90_s<k>")
    res = _mean_of(inter)
    out["interceptions_per90_observed_mean"] = res if res is not None else _empty(df)

    # 9. long_pass_share_observed
    long_p = _slot_matrix(df, "Long passes per 90_s<k>")
    res = _mean_ratio(long_p, passes)
    out["long_pass_share_observed"] = res if res is not None else _empty(df)

    return out.astype(float)