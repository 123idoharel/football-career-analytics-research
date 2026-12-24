def _num(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_cols(df, prefix, slots=range(1, 6)):
    return [_num(df, f"{prefix}_s{k}") for k in slots]


def _mean_frames(frames, index):
    if len(frames) == 0:
        return pd.Series(np.nan, index=index, dtype=float)
    return pd.concat(frames, axis=1).mean(axis=1, skipna=True)


def derive_features(df):
    slots = [1, 2, 3, 4, 5]
    index = df.index
    out = pd.DataFrame(index=index)

    # 1. Mean ground defensive duel win rate over observed slots
    def_duel = _slot_cols(df, "Defensive duels won, %", slots)
    out["def_duel_win_rate_mean_observed"] = _mean_frames(def_duel, index)

    # 2. Slope of successful defensive actions per 90 (recency-oriented, x = -k)
    acts = _slot_cols(df, "Successful defensive actions per 90", slots)
    A = np.column_stack([s.to_numpy(dtype=float) for s in acts]) if acts else np.empty((len(index), 0))
    slope = np.full(len(index), np.nan, dtype=float)
    k_arr = np.array(slots, dtype=float)
    for i in range(A.shape[0]):
        row = A[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            x = -k_arr[mask]
            y = row[mask]
            slope[i] = np.polyfit(x, y, 1)[0]
    out["successful_def_actions_per90_slope"] = pd.Series(slope, index=index, dtype=float)

    # 3. Tier-adjusted defensive output mean
    tiers = _slot_cols(df, "tier", slots)
    # tier columns are named tier_s<k>, so build them explicitly
    tiers = [_num(df, f"tier_s{k}") for k in slots]
    weighted = [a * (9 - t) for a, t in zip(acts, tiers)]
    out["tier_adjusted_def_output_mean"] = _mean_frames(weighted, index)

    # 4. Aerial duels won per 90, averaged over observed slots
    aer_vals = _slot_cols(df, "Aerial duels per 90", slots)
    aer_pct = _slot_cols(df, "Aerial duels won, %", slots)
    won_aer = [v * (p / 100.0) for v, p in zip(aer_vals, aer_pct)]
    out["won_aerial_duels_per90_mean"] = _mean_frames(won_aer, index)

    # 5. Signed tier change between two most recent seasons
    out["tier_change_into_current_league"] = _num(df, "tier_s1") - _num(df, "tier_s2")

    # 6. Minutes per appearance (guarded against zero matches)
    minutes = _slot_cols(df, "minutes", slots)
    matches = _slot_cols(df, "matches", slots)
    mpa = []
    for m, mt in zip(minutes, matches):
        mpa.append(m / mt.where(mt > 0))
    out["minutes_per_appearance_mean"] = _mean_frames(mpa, index)

    # 7. Mean injury days out over observed slots
    inj = [_num(df, f"inj_days_out_s{k}") for k in slots]
    out["injury_days_out_mean_observed"] = _mean_frames(inj, index)

    # 8. Mean accurate progressive pass percentage over observed slots
    prog = _slot_cols(df, "Accurate progressive passes, %", slots)
    out["accurate_progressive_passes_pct_mean"] = _mean_frames(prog, index)

    # 9. Successful long passes per 90 (volume times accuracy)
    long_vol = _slot_cols(df, "Long passes per 90", slots)
    long_acc = _slot_cols(df, "Accurate long passes, %", slots)
    succ_long = [v * (a / 100.0) for v, a in zip(long_vol, long_acc)]
    out["successful_long_passes_per90_mean"] = _mean_frames(succ_long, index)

    # 10. Within-season log change in market valuation (positivity guarded)
    mv_start = _slot_cols(df, "mv_season_start_eur", slots)
    mv_end = _slot_cols(df, "mv_season_end_eur", slots)
    momentum = []
    for s, e in zip(mv_start, mv_end):
        valid = (s > 0) & (e > 0)
        ratio = e.where(valid) / s.where(valid)
        momentum.append(np.log(ratio))
    out["market_valuation_momentum_mean"] = _mean_frames(momentum, index)

    return out