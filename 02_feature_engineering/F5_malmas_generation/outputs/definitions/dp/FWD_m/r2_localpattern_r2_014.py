def _get_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_slots(df, stem, n_slots=5):
    return [_get_series(df, f"{stem}_s{k}") for k in range(1, n_slots + 1)]


def _slot_matrix(df, stem, n_slots=5):
    cols = _get_slots(df, stem, n_slots)
    return np.column_stack([c.to_numpy(dtype=float) for c in cols])


def _safe_ratio(num, den):
    den_clean = den.where(den > 0)
    return num / den_clean


def _row_slope(vals):
    n_slots = vals.shape[1]
    out = np.full(vals.shape[0], np.nan)
    k_idx = np.arange(1, n_slots + 1)
    for i in range(vals.shape[0]):
        row = vals[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            t = -k_idx[mask].astype(float)
            y = row[mask]
            out[i] = np.polyfit(t, y, 1)[0]
    return out


def _row_peak_minus_recent(vals):
    out = np.full(vals.shape[0], np.nan)
    for i in range(vals.shape[0]):
        row = vals[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2 and not np.isnan(row[0]):
            out[i] = np.max(row[mask]) - row[0]
    return out


def _row_std_ddof0(vals):
    out = np.full(vals.shape[0], np.nan)
    for i in range(vals.shape[0]):
        row = vals[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            out[i] = np.std(row[mask], ddof=0)
    return out


def _row_aerial_won_mean(agg_vals, pct_vals):
    out = np.full(agg_vals.shape[0], np.nan)
    for i in range(agg_vals.shape[0]):
        a = agg_vals[i]
        p = pct_vals[i]
        valid = ~np.isnan(a) & ~np.isnan(p)
        if valid.any():
            w = a[valid] * p[valid] / 100.0
            out[i] = np.mean(w)
    return out


def derive_features(df):
    result = {}

    # 1. aerial_share_of_duels_s1
    aerial_s1 = _get_series(df, "Aerial duels per 90_s1")
    duels_s1 = _get_series(df, "Duels per 90_s1")
    result["aerial_share_of_duels_s1"] = _safe_ratio(aerial_s1, duels_s1)

    # 2. progressive_passes_trend_slope_obs
    pp_vals = _slot_matrix(df, "Progressive passes per 90")
    result["progressive_passes_trend_slope_obs"] = _row_slope(pp_vals)

    # 3. progressive_passes_peak_minus_recent_obs
    result["progressive_passes_peak_minus_recent_obs"] = _row_peak_minus_recent(pp_vals)

    # 4. shots_on_target_pct_volatility_obs
    sot_vals = _slot_matrix(df, "Shots on target, %")
    result["shots_on_target_pct_volatility_obs"] = _row_std_ddof0(sot_vals)

    # 5. tier_adjusted_goal_output_s1
    goals_np_s1 = _get_series(df, "Non-penalty goals per 90_s1")
    tier_s1 = _get_series(df, "tier_s1")
    tier_d = _get_series(df, "tier_d")
    tier_ratio = tier_s1 / tier_d.where(tier_d > 0)
    result["tier_adjusted_goal_output_s1"] = goals_np_s1 * tier_ratio

    # 6. club_tier_step_at_move
    club_tier_s1 = _get_series(df, "club_tier_s1")
    club_tier_d = _get_series(df, "club_tier_d")
    result["club_tier_step_at_move"] = club_tier_d - club_tier_s1

    # 7. offensive_duel_share_of_duels_s1
    off_duels_s1 = _get_series(df, "Offensive duels per 90_s1")
    result["offensive_duel_share_of_duels_s1"] = _safe_ratio(off_duels_s1, duels_s1)

    # 8. aerial_duels_won_per90_mean_obs
    aerial_vals = _slot_matrix(df, "Aerial duels per 90")
    aerial_pct_vals = _slot_matrix(df, "Aerial duels won, %")
    result["aerial_duels_won_per90_mean_obs"] = _row_aerial_won_mean(aerial_vals, aerial_pct_vals)

    # 9. goals_minus_xg_per90_recent_obs
    goals_s1 = _get_series(df, "Goals per 90_s1")
    xg_s1 = _get_series(df, "xG per 90_s1")
    result["goals_minus_xg_per90_recent_obs"] = goals_s1 - xg_s1

    out = pd.DataFrame(
        {
            name: (values if isinstance(values, pd.Series) else pd.Series(values, index=df.index))
            for name, values in result.items()
        },
        index=df.index,
    )
    return out