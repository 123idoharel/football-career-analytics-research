def _numeric_column(df, col, index):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(index), np.nan, dtype=float)


def _slot_matrix(df, prefix, slots, index):
    cols = [_numeric_column(df, f"{prefix}{k}", index) for k in slots]
    return np.column_stack(cols) if cols else np.empty((len(index), 0))


def _run_length_from_newest(mat, threshold):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        if np.isnan(mat[i, 0]):
            continue
        run = 0
        for j in range(mat.shape[1]):
            v = mat[i, j]
            if np.isnan(v) or v < threshold:
                break
            run += 1
        out[i] = float(run)
    return out


def _level_crossings_oldest_to_newest(mat_oldest_first, min_obs=3):
    n = mat_oldest_first.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        row = mat_oldest_first[i]
        vals = row[~np.isnan(row)]
        if vals.size < min_obs:
            continue
        m = vals.mean()
        sides = np.sign(vals - m)
        sides = sides[sides != 0]
        if sides.size < 2:
            out[i] = 0.0
        else:
            out[i] = float(np.sum(sides[1:] != sides[:-1]))
    return out


def _safe_ratio(num, den, valid_den_positive=True):
    out = np.full(num.shape, np.nan, dtype=float)
    ok = ~np.isnan(num) & ~np.isnan(den)
    if valid_den_positive:
        ok &= den > 0
    else:
        ok &= den != 0
    out[ok] = num[ok] / den[ok]
    return out


def derive_features(df):
    index = df.index
    n = len(df)
    out = pd.DataFrame(index=index)

    # 1. valuation_regime_run_length
    mv_newest_first = _slot_matrix(df, "mv_start_eur_s", range(1, 6), index)
    out["valuation_regime_run_length"] = _run_length_from_newest(mv_newest_first, 5_000_000)

    # 2. defensive_volume_level_crossings
    def_mat = _slot_matrix(
        df, "Successful defensive actions per 90_s", range(1, 6), index
    )
    def_oldest_first = def_mat[:, ::-1]
    out["defensive_volume_level_crossings"] = _level_crossings_oldest_to_newest(
        def_oldest_first, min_obs=3
    )

    # 3. intra_season_valuation_momentum_s1
    mv_s1 = _numeric_column(df, "mv_start_eur_s1", index)
    mv_end_s1 = _numeric_column(df, "mv_end_eur_s1", index)
    mom = np.full(n, np.nan, dtype=float)
    ok = (~np.isnan(mv_s1)) & (~np.isnan(mv_end_s1)) & (mv_s1 > 0) & (mv_end_s1 > 0)
    mom[ok] = np.log(mv_end_s1[ok]) - np.log(mv_s1[ok])
    out["intra_season_valuation_momentum_s1"] = mom

    # 4. aerial_dominance_regime_share
    won_pct = _slot_matrix(df, "Aerial duels won, %_s", range(1, 6), index)
    aerial_p90 = _slot_matrix(df, "Aerial duels per 90_s", range(1, 6), index)
    both = ~np.isnan(won_pct) & ~np.isnan(aerial_p90)
    flags = (won_pct >= 55) & (aerial_p90 >= 3.5)
    flags = np.where(both, flags.astype(float), np.nan)
    counts = both.sum(axis=1).astype(float)
    sums = np.nansum(flags, axis=1)
    share = np.full(n, np.nan, dtype=float)
    nz = counts > 0
    share[nz] = sums[nz] / counts[nz]
    out["aerial_dominance_regime_share"] = share

    # 5. block_share_of_defensive_actions_s1
    blocked_s1 = _numeric_column(df, "Shots blocked per 90_s1", index)
    def_s1 = _numeric_column(df, "Successful defensive actions per 90_s1", index)
    out["block_share_of_defensive_actions_s1"] = _safe_ratio(blocked_s1, def_s1, True)

    # 6. ground_vs_aerial_contest_mix_s1
    ground_s1 = _numeric_column(df, "Defensive duels per 90_s1", index)
    aerial_s1 = _numeric_column(df, "Aerial duels per 90_s1", index)
    total = ground_s1 + aerial_s1
    mix = np.full(n, np.nan, dtype=float)
    ok = (~np.isnan(ground_s1)) & (~np.isnan(aerial_s1)) & (total > 0)
    mix[ok] = ground_s1[ok] / total[ok]
    out["ground_vs_aerial_contest_mix_s1"] = mix

    # 7. tackle_to_foul_aggression_s1
    sliding_s1 = _numeric_column(df, "Sliding tackles per 90_s1", index)
    fouls_s1 = _numeric_column(df, "Fouls per 90_s1", index)
    out["tackle_to_foul_aggression_s1"] = _safe_ratio(sliding_s1, fouls_s1, True)

    return out