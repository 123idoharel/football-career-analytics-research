def _num_col(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _market_value_per_minute_s1(df):
    cols = ["mv_end_eur_s1", "minutes_s1"]
    out = _nan_series(df)
    if not _has_cols(df, cols):
        return out
    mv = _num_col(df, "mv_end_eur_s1")
    mins = _num_col(df, "minutes_s1")
    valid = mv.notna() & mins.notna() & (mins > 0)
    out[valid] = mv[valid] / mins[valid]
    return out


def _log_market_value_vs_career_peak_fee_s1(df):
    cols = ["mv_end_eur_s1", "tm_prior_max_fee_eur_s1"]
    out = _nan_series(df)
    if not _has_cols(df, cols):
        return out
    mv = _num_col(df, "mv_end_eur_s1")
    fee = _num_col(df, "tm_prior_max_fee_eur_s1")
    valid = mv.notna() & fee.notna() & (mv > 0) & (fee > 0)
    out[valid] = np.log(mv[valid] / fee[valid])
    return out


def _product_over_100(df, a_col, b_col):
    out = _nan_series(df)
    if not _has_cols(df, [a_col, b_col]):
        return out
    a = _num_col(df, a_col)
    b = _num_col(df, b_col)
    valid = a.notna() & b.notna()
    out[valid] = a[valid] * b[valid] / 100.0
    return out


def _sum_two(df, a_col, b_col):
    out = _nan_series(df)
    if not _has_cols(df, [a_col, b_col]):
        return out
    a = _num_col(df, a_col)
    b = _num_col(df, b_col)
    valid = a.notna() & b.notna()
    out[valid] = a[valid] + b[valid]
    return out


def _diff_two(df, a_col, b_col):
    out = _nan_series(df)
    if not _has_cols(df, [a_col, b_col]):
        return out
    a = _num_col(df, a_col)
    b = _num_col(df, b_col)
    valid = a.notna() & b.notna()
    out[valid] = a[valid] - b[valid]
    return out


def _defensive_duel_win_trend_slope(df):
    out = _nan_series(df)
    win_cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    if "Defensive duels won, %_s1" not in df.columns:
        return out
    ys, valids, xs = [], [], []
    for k, col in enumerate(win_cols, start=1):
        if col in df.columns:
            y = _num_col(df, col)
        else:
            y = _nan_series(df)
        v = y.notna()
        ys.append(y.fillna(0.0).to_numpy())
        valids.append(v.to_numpy().astype(float))
        xs.append(-float(k))
    n = np.zeros(len(df))
    sx = np.zeros(len(df))
    sy = np.zeros(len(df))
    sxy = np.zeros(len(df))
    sxx = np.zeros(len(df))
    for x, y, v in zip(xs, ys, valids):
        n += v
        sx += x * v
        sy += y * v
        sxy += x * y * v
        sxx += x * x * v
    denom = n * sxx - sx ** 2
    ok = (n >= 2) & (denom != 0)
    slope = np.full(len(df), np.nan)
    slope[ok] = ((n * sxy - sx * sy)[ok]) / denom[ok]
    out[:] = slope
    return out


def _defensive_action_mix_share_s1(df):
    cols = [
        "Successful defensive actions per 90_s1",
        "Shots blocked per 90_s1",
        "Interceptions per 90_s1",
    ]
    out = _nan_series(df)
    if not _has_cols(df, cols):
        return out
    total = _num_col(df, cols[0])
    blocks = _num_col(df, cols[1])
    inter = _num_col(df, cols[2])
    valid = total.notna() & blocks.notna() & inter.notna() & (total != 0)
    out[valid] = (blocks[valid] + inter[valid]) / total[valid]
    return out


def _ground_duels_won_per_90_s1(df):
    return _product_over_100(df, "Defensive duels per 90_s1", "Defensive duels won, %_s1")


def _possession_adjusted_ball_winning_success_s1(df):
    return _product_over_100(df, "PAdj Interceptions_s1", "Defensive duels won, %_s1")


def _accurate_final_third_passes_per_90_s1(df):
    return _product_over_100(
        df, "Passes to final third per 90_s1", "Accurate passes to final third, %_s1"
    )


def _expected_goal_contributions_per_90_s1(df):
    return _sum_two(df, "xG per 90_s1", "xA per 90_s1")


def _overall_duel_volume_change_s1_s2(df):
    return _diff_two(df, "Duels per 90_s1", "Duels per 90_s2")


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["market_value_per_minute_s1"] = _market_value_per_minute_s1(df)
    out["log_market_value_vs_career_peak_fee_s1"] = _log_market_value_vs_career_peak_fee_s1(df)
    out["ground_duels_won_per_90_s1"] = _ground_duels_won_per_90_s1(df)
    out["possession_adjusted_ball_winning_success_s1"] = _possession_adjusted_ball_winning_success_s1(df)
    out["accurate_final_third_passes_per_90_s1"] = _accurate_final_third_passes_per_90_s1(df)
    out["expected_goal_contributions_per_90_s1"] = _expected_goal_contributions_per_90_s1(df)
    out["defensive_duel_win_trend_slope"] = _defensive_duel_win_trend_slope(df)
    out["defensive_action_mix_share_s1"] = _defensive_action_mix_share_s1(df)
    out["overall_duel_volume_change_s1_s2"] = _overall_duel_volume_change_s1_s2(df)
    return out