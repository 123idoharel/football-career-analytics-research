def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _ratio(df, num_col, den_col):
    if not _has_all(df, [num_col, den_col]):
        return _nan_series(df)
    num = _numeric(df, num_col)
    den = _numeric(df, den_col)
    valid = den > 0  # NaN > 0 evaluates to False
    result = num / den.where(valid)
    return result.where(valid & num.notna())


def _weighted_mean(df, value_cols, weight_cols):
    if not (_has_all(df, value_cols) and _has_all(df, weight_cols)):
        return _nan_series(df)
    n = len(df)
    num = np.zeros(n)
    den = np.zeros(n)
    seen = np.zeros(n, dtype=bool)
    for vc, wc in zip(value_cols, weight_cols):
        v = _numeric(df, vc).to_numpy()
        w = _numeric(df, wc).to_numpy()
        ok = ~np.isnan(v) & ~np.isnan(w)
        num[ok] += v[ok] * w[ok]
        den[ok] += w[ok]
        seen |= ok
    valid = seen & (den > 0)
    out = np.full(n, np.nan)
    out[valid] = num[valid] / den[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _mean_diff(df, a_cols, b_cols):
    if not (_has_all(df, a_cols) and _has_all(df, b_cols)):
        return _nan_series(df)
    n = len(df)
    sums = np.zeros(n)
    cnt = np.zeros(n)
    for ac, bc in zip(a_cols, b_cols):
        a = _numeric(df, ac).to_numpy()
        b = _numeric(df, bc).to_numpy()
        ok = ~np.isnan(a) & ~np.isnan(b)
        sums[ok] += a[ok] - b[ok]
        cnt[ok] += 1
    out = np.full(n, np.nan)
    valid = cnt > 0
    out[valid] = sums[valid] / cnt[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _injury_free_share(df, cols):
    if not _has_all(df, cols):
        return _nan_series(df)
    n = len(df)
    zero_cnt = np.zeros(n)
    obs_cnt = np.zeros(n)
    for c in cols:
        v = _numeric(df, c).to_numpy()
        obs = ~np.isnan(v)
        obs_cnt[obs] += 1
        zero_cnt[obs & (v == 0)] += 1
    out = np.full(n, np.nan)
    valid = obs_cnt > 0
    out[valid] = zero_cnt[valid] / obs_cnt[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _shift_vs_observed_mean(df, current_col, all_cols):
    if not _has_all(df, all_cols):
        return _nan_series(df)
    n = len(df)
    sums = np.zeros(n)
    cnt = np.zeros(n)
    for c in all_cols:
        v = _numeric(df, c).to_numpy()
        ok = ~np.isnan(v)
        sums[ok] += v[ok]
        cnt[ok] += 1
    cur = _numeric(df, current_col).to_numpy()
    out = np.full(n, np.nan)
    valid = (cnt > 0) & ~np.isnan(cur)
    out[valid] = cur[valid] - sums[valid] / cnt[valid]
    return pd.Series(out, index=df.index, dtype=float)


def derive_features(df):
    slots = [1, 2, 3, 4, 5]

    minutes_cols = [f"minutes_s{k}" for k in slots]
    tier_cols = [f"tier_s{k}" for k in slots]

    goals_cols = [f"Goals per 90_s{k}" for k in slots]
    xg_cols = [f"xG per 90_s{k}" for k in slots]

    assists_cols = [f"Assists per 90_s{k}" for k in slots]
    xa_cols = [f"xA per 90_s{k}" for k in slots]

    inj_cols = [f"inj_days_out_s{k}" for k in slots]

    pass_len_cols = [f"Average pass length, m_s{k}" for k in slots]

    duel_pct_cols = [f"Duels won, %_s{k}" for k in slots]
    duel_p90_cols = [f"Duels per 90_s{k}" for k in slots]

    out = pd.DataFrame(index=df.index)

    out["minutes_weighted_career_tier"] = _weighted_mean(df, tier_cols, minutes_cols)

    out["finishing_over_expectation_mean"] = _mean_diff(df, goals_cols, xg_cols)

    out["paid_transfer_share_s1"] = _ratio(
        df, "tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"
    )

    out["carry_to_pass_progression_ratio_s1"] = _ratio(
        df, "Progressive runs per 90_s1", "Progressive passes per 90_s1"
    )

    out["xg_per_shot_s1"] = _ratio(df, "xG per 90_s1", "Shots per 90_s1")

    out["creative_over_expectation_mean"] = _mean_diff(df, assists_cols, xa_cols)

    out["injury_free_season_share"] = _injury_free_share(df, inj_cols)

    out["pass_length_shift_vs_observed_mean"] = _shift_vs_observed_mean(
        df, "Average pass length, m_s1", pass_len_cols
    )

    out["duel_volume_weighted_win_rate"] = _weighted_mean(
        df, duel_pct_cols, duel_p90_cols
    )

    return out