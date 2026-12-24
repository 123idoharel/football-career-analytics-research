def _to_numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(num, den):
    den = den.where(den != 0)
    return num / den


def _collect_slots(df, prefix):
    slots = {}
    for col in df.columns:
        s = str(col)
        if s.startswith(prefix):
            suffix_part = s[len(prefix):]
            if suffix_part.isdigit():
                slots[int(suffix_part)] = col
    return slots


def _tier_weighted_interceptions_s1(df):
    inter = _to_numeric_column(df, "Interceptions per 90_s1")
    tier = _to_numeric_column(df, "tier_s1")
    if inter is None or tier is None:
        return _nan_series(df)
    weight = (9 - tier) / 8
    return inter * weight


def _block_to_defensive_action_ratio_s1(df):
    blocks = _to_numeric_column(df, "Shots blocked per 90_s1")
    actions = _to_numeric_column(df, "Successful defensive actions per 90_s1")
    if blocks is None or actions is None:
        return _nan_series(df)
    return _safe_divide(blocks, actions)


def _progressive_pass_share_s1(df):
    prog = _to_numeric_column(df, "Progressive passes per 90_s1")
    passes = _to_numeric_column(df, "Passes per 90_s1")
    if prog is None or passes is None:
        return _nan_series(df)
    return _safe_divide(prog, passes)


def _pass_completion_volume_weighted_career(df):
    acc_slots = _collect_slots(df, "Accurate passes, %_s")
    pas_slots = _collect_slots(df, "Passes per 90_s")
    common = sorted(set(acc_slots) & set(pas_slots))
    if not common:
        return _nan_series(df)

    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    seen = pd.Series(False, index=df.index)

    for k in common:
        acc = pd.to_numeric(df[acc_slots[k]], errors="coerce")
        pas = pd.to_numeric(df[pas_slots[k]], errors="coerce")
        valid = acc.notna() & pas.notna()
        num = num.add((acc / 100 * pas).where(valid, 0.0), fill_value=0.0)
        den = den.add(pas.where(valid, 0.0), fill_value=0.0)
        seen = seen | valid

    den_safe = den.where(den > 0)
    result = 100 * num / den_safe
    return result.where(seen)


def _market_value_vs_peak_fee_log_s1(df):
    mv = _to_numeric_column(df, "mv_start_eur_s1")
    tm = _to_numeric_column(df, "tm_prior_max_fee_eur_s1")
    if mv is None or tm is None:
        return _nan_series(df)
    valid = mv.gt(0) & tm.gt(0)
    ratio = mv.where(valid) / tm.where(valid)
    return np.log(ratio)


def _injury_spells_per_match_career(df):
    inj_slots = _collect_slots(df, "inj_count_s")
    match_slots = _collect_slots(df, "matches_s")
    common = sorted(set(inj_slots) & set(match_slots))
    if not common:
        return _nan_series(df)

    inj_sum = pd.Series(0.0, index=df.index)
    match_sum = pd.Series(0.0, index=df.index)
    seen = pd.Series(False, index=df.index)

    for k in common:
        inj = pd.to_numeric(df[inj_slots[k]], errors="coerce")
        mat = pd.to_numeric(df[match_slots[k]], errors="coerce")
        valid = inj.notna() & mat.notna()
        inj_sum = inj_sum.add(inj.where(valid, 0.0), fill_value=0.0)
        match_sum = match_sum.add(mat.where(valid, 0.0), fill_value=0.0)
        seen = seen | valid

    match_safe = match_sum.where(match_sum > 0)
    result = inj_sum / match_safe
    return result.where(seen)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["tier_weighted_interceptions_s1"] = _tier_weighted_interceptions_s1(df)
    out["block_to_defensive_action_ratio_s1"] = _block_to_defensive_action_ratio_s1(df)
    out["progressive_pass_share_s1"] = _progressive_pass_share_s1(df)
    out["pass_completion_volume_weighted_career"] = _pass_completion_volume_weighted_career(df)
    out["market_value_vs_peak_fee_log_s1"] = _market_value_vs_peak_fee_log_s1(df)
    out["injury_spells_per_match_career"] = _injury_spells_per_match_career(df)
    return out[[
        "tier_weighted_interceptions_s1",
        "block_to_defensive_action_ratio_s1",
        "progressive_pass_share_s1",
        "pass_completion_volume_weighted_career",
        "market_value_vs_peak_fee_log_s1",
        "injury_spells_per_match_career",
    ]]