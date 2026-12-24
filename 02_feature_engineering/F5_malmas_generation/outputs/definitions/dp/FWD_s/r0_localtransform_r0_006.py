def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(numer, denom, valid_mask):
    result = pd.Series(np.nan, index=numer.index, dtype=float)
    safe_denom = denom.where(valid_mask)
    ratio = numer / safe_denom
    result[valid_mask] = ratio[valid_mask]
    return result


def _group_zscore(values, groups):
    valid = values.notna() & groups.notna()
    out = pd.Series(np.nan, index=values.index, dtype=float)
    if valid.sum() == 0:
        return out
    v = values[valid]
    g = groups[valid]
    grp_mean = v.groupby(g).transform("mean")
    grp_std = v.groupby(g).transform("std")
    z = (v - grp_mean) / grp_std.where(grp_std > 0)
    out[valid] = z
    return out


def derive_features(df):
    required = {
        "np_goals_minus_xg_per90": ["Non-penalty goals per 90", "xG per 90"],
        "xg_per90_tier_zscore": ["xG per 90", "tier"],
        "xg_per_shot": ["xG per 90", "Shots per 90"],
        "tier_step_change": ["tier", "tier_d"],
        "log_valuation_momentum": ["mv_pre_transfer_eur", "mv_season_start_eur"],
        "creator_share_of_threat": ["xA per 90", "xG per 90"],
        "aerial_wins_per90": ["Aerial duels per 90", "Aerial duels won, %"],
        "minutes_per_appearance": ["minutes", "matches"],
        "is_penalty_taker": ["Penalties taken"],
        "avg_injury_spell_days": ["inj_days_out", "inj_count"],
    }
    present = set(df.columns)
    available = {k: all(c in present for c in v) for k, v in required.items()}

    out = pd.DataFrame(index=df.index)

    # 1. Non-penalty goals minus xG per 90
    if available["np_goals_minus_xg_per90"]:
        npg = _numeric_series(df, "Non-penalty goals per 90")
        xg = _numeric_series(df, "xG per 90")
        out["np_goals_minus_xg_per90"] = npg - xg
    else:
        out["np_goals_minus_xg_per90"] = np.nan

    # 2. xG per 90 z-score within tier
    if available["xg_per90_tier_zscore"]:
        xg = _numeric_series(df, "xG per 90")
        tier = df["tier"]
        out["xg_per90_tier_zscore"] = _group_zscore(xg, tier)
    else:
        out["xg_per90_tier_zscore"] = np.nan

    # 3. xG per shot
    if available["xg_per_shot"]:
        xg = _numeric_series(df, "xG per 90")
        shots = _numeric_series(df, "Shots per 90")
        valid = shots > 0
        out["xg_per_shot"] = _safe_divide(xg, shots, valid)
    else:
        out["xg_per_shot"] = np.nan

    # 4. Tier step change
    if available["tier_step_change"]:
        tier = _numeric_series(df, "tier")
        tier_d = _numeric_series(df, "tier_d")
        out["tier_step_change"] = tier_d - tier
    else:
        out["tier_step_change"] = np.nan

    # 5. Log valuation momentum
    if available["log_valuation_momentum"]:
        pre = _numeric_series(df, "mv_pre_transfer_eur")
        start = _numeric_series(df, "mv_season_start_eur")
        valid = (pre > 0) & (start > 0)
        ratio = _safe_divide(pre, start, valid)
        log_vals = pd.Series(np.nan, index=df.index, dtype=float)
        log_vals[valid] = np.log(ratio[valid].to_numpy())
        out["log_valuation_momentum"] = log_vals
    else:
        out["log_valuation_momentum"] = np.nan

    # 6. Creator share of threat
    if available["creator_share_of_threat"]:
        xa = _numeric_series(df, "xA per 90")
        xg = _numeric_series(df, "xG per 90")
        total = xa + xg
        valid = total > 0
        out["creator_share_of_threat"] = _safe_divide(xa, total, valid)
    else:
        out["creator_share_of_threat"] = np.nan

    # 7. Aerial wins per 90
    if available["aerial_wins_per90"]:
        aer = _numeric_series(df, "Aerial duels per 90")
        pct = _numeric_series(df, "Aerial duels won, %")
        out["aerial_wins_per90"] = aer * pct / 100
    else:
        out["aerial_wins_per90"] = np.nan

    # 8. Minutes per appearance
    if available["minutes_per_appearance"]:
        minutes = _numeric_series(df, "minutes")
        matches = _numeric_series(df, "matches")
        valid = matches > 0
        out["minutes_per_appearance"] = _safe_divide(minutes, matches, valid)
    else:
        out["minutes_per_appearance"] = np.nan

    # 9. Penalty taker indicator
    if available["is_penalty_taker"]:
        pens = _numeric_series(df, "Penalties taken")
        ind = pd.Series(np.nan, index=df.index, dtype=float)
        ind[pens > 0] = 1.0
        ind[pens == 0] = 0.0
        out["is_penalty_taker"] = ind
    else:
        out["is_penalty_taker"] = np.nan

    # 10. Average injury spell days
    if available["avg_injury_spell_days"]:
        days = _numeric_series(df, "inj_days_out")
        count = _numeric_series(df, "inj_count")
        valid = count > 0
        out["avg_injury_spell_days"] = _safe_divide(days, count, valid)
    else:
        out["avg_injury_spell_days"] = np.nan

    return out