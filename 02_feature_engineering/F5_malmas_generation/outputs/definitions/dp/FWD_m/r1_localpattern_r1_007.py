def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_slot_matrix(df, base_name, n_slots=5):
    data = {}
    for k in range(1, n_slots + 1):
        data[k] = _get_numeric_column(df, f"{base_name}_s{k}")
    return pd.DataFrame(data, index=df.index, dtype=float)


def _slope_per_row(matrix):
    slots = np.array(sorted(matrix.columns), dtype=float)
    values = matrix.to_numpy(dtype=float)
    result = np.full(values.shape[0], np.nan, dtype=float)
    for i in range(values.shape[0]):
        row = values[i]
        mask = ~np.isnan(row)
        if mask.sum() < 2:
            continue
        t = -slots[mask]
        y = row[mask]
        result[i] = np.polyfit(t, y, 1)[0]
    return pd.Series(result, index=matrix.index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. goals_per_90_momentum_s1_vs_hist
    goals = _get_slot_matrix(df, "Goals per 90")
    s1 = goals[1]
    older = goals[[2, 3, 4, 5]]
    older_count = older.notna().sum(axis=1)
    older_mean = older.mean(axis=1)
    momentum = s1 - older_mean
    out["goals_per_90_momentum_s1_vs_hist"] = momentum.where(
        s1.notna() & (older_count >= 1)
    )

    # 2. offensive_duel_win_trend_obs
    duels = _get_slot_matrix(df, "Offensive duels won, %")
    out["offensive_duel_win_trend_obs"] = _slope_per_row(duels)

    # 3. box_touch_trend_obs
    box = _get_slot_matrix(df, "Touches in box per 90")
    out["box_touch_trend_obs"] = _slope_per_row(box)

    # 4. goal_conversion_volatility_obs
    conv = _get_slot_matrix(df, "Goal conversion, %")
    conv_count = conv.notna().sum(axis=1)
    conv_std = conv.std(axis=1, ddof=1)
    out["goal_conversion_volatility_obs"] = conv_std.where(conv_count >= 2)

    # 5. full_season_workload_share_obs
    minutes = _get_slot_matrix(df, "minutes")
    minutes_observed = minutes.notna().sum(axis=1)
    minutes_regular = (minutes >= 1500).sum(axis=1)
    workload_share = minutes_regular / minutes_observed.replace(0, np.nan)
    out["full_season_workload_share_obs"] = workload_share

    # 6. creation_output_gap_s1
    assists_s1 = _get_numeric_column(df, "Assists per 90_s1")
    xa_s1 = _get_numeric_column(df, "xA per 90_s1")
    out["creation_output_gap_s1"] = assists_s1 - xa_s1

    # 7. penalty_taker_share_obs
    pens = _get_slot_matrix(df, "Penalties taken")
    pens_observed = pens.notna().sum(axis=1)
    pens_taker = (pens > 0).sum(axis=1)
    penalty_share = pens_taker / pens_observed.replace(0, np.nan)
    out["penalty_taker_share_obs"] = penalty_share

    return out