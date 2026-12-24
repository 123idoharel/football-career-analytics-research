def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_cols(df, base):
    prefix = base + "_s"
    found = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix) and c[len(prefix):].isdigit():
            found.append((int(c[len(prefix):]), c))
    found.sort(key=lambda t: t[0])
    return [c for _, c in found]


def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def _safe_log_positive(series):
    s = pd.to_numeric(series, errors="coerce")
    s = s.where(s > 0)
    return np.log(s)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. season_valuation_drift_s1
    req = ["mv_start_eur_s1", "mv_end_eur_s1"]
    if _has_all(df, req):
        out["season_valuation_drift_s1"] = (
            _safe_log_positive(df["mv_end_eur_s1"])
            - _safe_log_positive(df["mv_start_eur_s1"])
        )
    else:
        out["season_valuation_drift_s1"] = _nan_series(df)

    # 2. mv_end_vs_career_peak_log_s1
    req = ["mv_end_eur_s1", "tm_prior_max_fee_eur_s1"]
    if _has_all(df, req):
        out["mv_end_vs_career_peak_log_s1"] = (
            _safe_log_positive(df["mv_end_eur_s1"])
            - _safe_log_positive(df["tm_prior_max_fee_eur_s1"])
        )
    else:
        out["mv_end_vs_career_peak_log_s1"] = _nan_series(df)

    # 3. ground_duel_win_mean_observed
    slot_cols = _slot_cols(df, "Defensive duels won, %")
    if slot_cols:
        vals = pd.concat(
            [pd.to_numeric(df[c], errors="coerce") for c in slot_cols], axis=1
        )
        out["ground_duel_win_mean_observed"] = vals.mean(axis=1, skipna=True)
    else:
        out["ground_duel_win_mean_observed"] = _nan_series(df)

    # 4. defensive_volume_x_success_s1
    req = ["Defensive duels per 90_s1", "Defensive duels won, %_s1"]
    if _has_all(df, req):
        out["defensive_volume_x_success_s1"] = (
            _num(df, "Defensive duels per 90_s1")
            * _num(df, "Defensive duels won, %_s1") / 100.0
        )
    else:
        out["defensive_volume_x_success_s1"] = _nan_series(df)

    # 5. final_third_entry_success_s1
    req = ["Passes to final third per 90_s1", "Accurate passes to final third, %_s1"]
    if _has_all(df, req):
        out["final_third_entry_success_s1"] = (
            _num(df, "Passes to final third per 90_s1")
            * _num(df, "Accurate passes to final third, %_s1") / 100.0
        )
    else:
        out["final_third_entry_success_s1"] = _nan_series(df)

    # 6. box_entry_pass_success_s1
    req = ["Passes to penalty area per 90_s1", "Accurate passes to penalty area, %_s1"]
    if _has_all(df, req):
        out["box_entry_pass_success_s1"] = (
            _num(df, "Passes to penalty area per 90_s1")
            * _num(df, "Accurate passes to penalty area, %_s1") / 100.0
        )
    else:
        out["box_entry_pass_success_s1"] = _nan_series(df)

    # 7. tier_step_valuation_momentum_s1_vs_s2
    req = ["tier_s1", "tier_s2", "mv_start_eur_s1", "mv_start_eur_s2"]
    if _has_all(df, req):
        tier1 = _num(df, "tier_s1")
        tier2 = _num(df, "tier_s2")
        log_diff = (
            _safe_log_positive(df["mv_start_eur_s1"])
            - _safe_log_positive(df["mv_start_eur_s2"])
        )
        out["tier_step_valuation_momentum_s1_vs_s2"] = (
            log_diff * np.sign(tier2 - tier1)
        )
    else:
        out["tier_step_valuation_momentum_s1_vs_s2"] = _nan_series(df)

    # 8. long_pass_distribution_range_mean
    passes_cols = _slot_cols(df, "Long passes per 90")
    acc_cols = _slot_cols(df, "Accurate long passes, %")
    slots = {}
    for c in passes_cols:
        slots.setdefault(c[len("Long passes per 90_s"):], {})["passes"] = c
    for c in acc_cols:
        slots.setdefault(c[len("Accurate long passes, %_s"):], {})["acc"] = c
    products = []
    for k, pair in slots.items():
        if "passes" in pair and "acc" in pair:
            prod = (
                pd.to_numeric(df[pair["passes"]], errors="coerce")
                * pd.to_numeric(df[pair["acc"]], errors="coerce") / 100.0
            )
            products.append(prod)
    if products:
        out["long_pass_distribution_range_mean"] = pd.concat(
            products, axis=1
        ).mean(axis=1, skipna=True)
    else:
        out["long_pass_distribution_range_mean"] = _nan_series(df)

    return out