def _get_numeric(df, name):
    if name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[name], errors="coerce").astype("float64")


def _observed_slots(df, base):
    prefix = base + "_s"
    slots = set()
    for col in df.columns:
        if isinstance(col, str) and col.startswith(prefix):
            tail = col[len(prefix):]
            if tail.isdigit():
                slots.add(int(tail))
    return sorted(slots)


def _slot_col(df, base, k):
    return _get_numeric(df, f"{base}_s{k}")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_end_to_prior_peak_fee_ratio_s1
    mv_end = _get_numeric(df, "mv_end_eur_s1")
    prior_max_fee = _get_numeric(df, "tm_prior_max_fee_eur_s1")
    mask = mv_end.notna() & prior_max_fee.notna() & (prior_max_fee > 0)
    out["mv_end_to_prior_peak_fee_ratio_s1"] = (mv_end / prior_max_fee).where(mask)

    # 2. paid_transfer_share_of_prior_moves_s1
    paid_count = _get_numeric(df, "tm_prior_paid_transfer_count_s1")
    move_count = _get_numeric(df, "tm_prior_move_count_s1")
    mask = paid_count.notna() & move_count.notna() & (move_count > 0)
    out["paid_transfer_share_of_prior_moves_s1"] = (paid_count / move_count).where(mask)

    # 3. forward_pass_accuracy_volume_weighted_career
    acc_base = "Accurate forward passes, %"
    vol_base = "Forward passes per 90"
    slots = sorted(set(_observed_slots(df, acc_base)) | set(_observed_slots(df, vol_base)))
    weighted_num = pd.Series(0.0, index=df.index)
    weighted_den = pd.Series(0.0, index=df.index)
    for k in slots:
        acc_k = _slot_col(df, acc_base, k)
        vol_k = _slot_col(df, vol_base, k)
        valid = acc_k.notna() & vol_k.notna()
        weighted_num = weighted_num + (acc_k / 100.0 * vol_k).where(valid, 0.0)
        weighted_den = weighted_den + vol_k.where(valid, 0.0)
    fwd_mask = weighted_den > 0
    out["forward_pass_accuracy_volume_weighted_career"] = (
        100.0 * weighted_num / weighted_den
    ).where(fwd_mask)

    # 4. defensive_duels_won_per90_s1
    duels_per90 = _get_numeric(df, "Defensive duels per 90_s1")
    duels_won_pct = _get_numeric(df, "Defensive duels won, %_s1")
    out["defensive_duels_won_per90_s1"] = duels_per90 * duels_won_pct / 100.0

    # 5. progressive_pass_share_s1
    prog_passes = _get_numeric(df, "Progressive passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    mask = prog_passes.notna() & passes.notna() & (passes != 0)
    out["progressive_pass_share_s1"] = (prog_passes / passes).where(mask)

    # 6. expected_goal_contribution_career_mean
    xg_base = "xG per 90"
    xa_base = "xA per 90"
    xg_xa_slots = sorted(set(_observed_slots(df, xg_base)) & set(_observed_slots(df, xa_base)))
    xg_xa_sum = pd.Series(0.0, index=df.index)
    xg_xa_count = pd.Series(0.0, index=df.index)
    for k in xg_xa_slots:
        xg_k = _slot_col(df, xg_base, k)
        xa_k = _slot_col(df, xa_base, k)
        valid = xg_k.notna() & xa_k.notna()
        xg_xa_sum = xg_xa_sum + (xg_k + xa_k).where(valid, 0.0)
        xg_xa_count = xg_xa_count + valid.astype("float64")
    out["expected_goal_contribution_career_mean"] = (
        xg_xa_sum / xg_xa_count
    ).where(xg_xa_count > 0)

    # 7. yellow_cards_per90_career_mean
    yc_base = "Yellow cards per 90"
    yc_slots = _observed_slots(df, yc_base)
    yc_sum = pd.Series(0.0, index=df.index)
    yc_count = pd.Series(0.0, index=df.index)
    for k in yc_slots:
        yc_k = _slot_col(df, yc_base, k)
        valid = yc_k.notna()
        yc_sum = yc_sum + yc_k.where(valid, 0.0)
        yc_count = yc_count + valid.astype("float64")
    out["yellow_cards_per90_career_mean"] = (yc_sum / yc_count).where(yc_count > 0)

    return out