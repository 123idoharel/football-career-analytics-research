def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _joint_slot_pairs(df, tpl_a, tpl_b):
    pairs = []
    for k in range(1, 6):
        a = _get_numeric(df, tpl_a.format(k))
        b = _get_numeric(df, tpl_b.format(k))
        if a is None or b is None:
            continue
        pairs.append((a, b))
    return pairs


def _joint_sums(pairs, index, fn):
    total = pd.Series(0.0, index=index, dtype=float)
    count = pd.Series(0.0, index=index, dtype=float)
    for a, b in pairs:
        mask = a.notna() & b.notna()
        vals = fn(a, b).where(mask, 0.0)
        total = total + vals
        count = count + mask.astype(float)
    return total, count


def _safe_log_diff(a, b):
    out = pd.Series(np.nan, index=a.index, dtype=float)
    mask = (a > 0) & (b > 0)
    if mask.any():
        vals = [math.log(x) - math.log(y) for x, y in zip(a[mask], b[mask])]
        out.loc[mask] = vals
    return out


def build_gk_derived_features(df):
    index = df.index
    out = {}

    # 1. gk_club_tier_gain_since_oldest_observed
    s1 = _get_numeric(df, "club_tier_s1")
    if s1 is None:
        out["gk_club_tier_gain_since_oldest_observed"] = _nan_series(index)
    else:
        oldest = _nan_series(index)
        for k in range(2, 6):
            sk = _get_numeric(df, f"club_tier_s{k}")
            if sk is None:
                continue
            oldest = sk.where(sk.notna(), oldest)  # higher k overrides -> highest observed k
        out["gk_club_tier_gain_since_oldest_observed"] = (oldest - s1).where(
            oldest.notna() & s1.notna()
        )

    # 2. gk_paid_transfers_per_career_year
    tm = _get_numeric(df, "tm_prior_paid_transfer_count_s1")
    age = _get_numeric(df, "age_s1")
    if tm is None or age is None:
        out["gk_paid_transfers_per_career_year"] = _nan_series(index)
    else:
        denom = (age - 16).clip(lower=1)
        valid = tm.notna() & age.notna() & denom.notna()
        out["gk_paid_transfers_per_career_year"] = (tm / denom.where(valid)).where(valid)

    # 3. gk_completed_vertical_passes_per_90
    vp = _get_numeric(df, "Vertical passes per 90_s1")
    vp_acc = _get_numeric(df, "Accurate vertical passes, %_s1")
    if vp is None or vp_acc is None:
        out["gk_completed_vertical_passes_per_90"] = _nan_series(index)
    else:
        out["gk_completed_vertical_passes_per_90"] = vp * vp_acc / 100.0

    # 4. gk_aerial_duels_won_per_90_observed
    pairs = _joint_slot_pairs(df, "Aerial duels per 90_s{}", "Aerial duels won, %_s{}")
    if not pairs:
        out["gk_aerial_duels_won_per_90_observed"] = _nan_series(index)
    else:
        total, count = _joint_sums(pairs, index, lambda a, b: a * b / 100.0)
        out["gk_aerial_duels_won_per_90_observed"] = (total / count.where(count > 0)).where(count > 0)

    # 5. gk_conceded_to_xg_against_ratio_observed
    pairs = _joint_slot_pairs(df, "Conceded goals per 90_s{}", "xG against per 90_s{}")
    if not pairs:
        out["gk_conceded_to_xg_against_ratio_observed"] = _nan_series(index)
    else:
        conc_sum, count = _joint_sums(pairs, index, lambda a, b: a)
        xg_sum, _ = _joint_sums(pairs, index, lambda a, b: b)
        valid = (count > 0) & (xg_sum > 0)
        out["gk_conceded_to_xg_against_ratio_observed"] = (
            conc_sum / xg_sum.where(valid)
        ).where(valid)

    # 6. gk_log_market_value_to_peak_fee_ratio
    mv = _get_numeric(df, "mv_start_eur_s1")
    peak = _get_numeric(df, "tm_prior_max_fee_eur_s1")
    if mv is None or peak is None:
        out["gk_log_market_value_to_peak_fee_ratio"] = _nan_series(index)
    else:
        out["gk_log_market_value_to_peak_fee_ratio"] = _safe_log_diff(mv, peak)

    # 7. gk_clean_sheet_rate_mean_observed
    cs_cols = [
        _get_numeric(df, f"clean_sheet_rate_s{k}") for k in range(1, 6)
    ]
    cs_cols = [c for c in cs_cols if c is not None]
    if not cs_cols:
        out["gk_clean_sheet_rate_mean_observed"] = _nan_series(index)
    else:
        cs_df = pd.concat(cs_cols, axis=1)
        out["gk_clean_sheet_rate_mean_observed"] = cs_df.mean(axis=1, skipna=True)

    # 8. gk_injury_days_per_1000_minutes_observed
    pairs = _joint_slot_pairs(df, "inj_days_out_s{}", "minutes_s{}")
    if not pairs:
        out["gk_injury_days_per_1000_minutes_observed"] = _nan_series(index)
    else:
        inj_sum, _ = _joint_sums(pairs, index, lambda a, b: a)
        min_sum, count = _joint_sums(pairs, index, lambda a, b: b)
        valid = (count > 0) & (min_sum > 0)
        out["gk_injury_days_per_1000_minutes_observed"] = (
            1000.0 * inj_sum / min_sum.where(valid)
        ).where(valid)

    return pd.DataFrame(out, index=index)