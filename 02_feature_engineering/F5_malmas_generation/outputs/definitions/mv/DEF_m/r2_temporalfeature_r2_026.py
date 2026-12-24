def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_cols(df, template, k_values=range(1, 6)):
    return [_numeric_col(df, template.format(k=k)) for k in k_values]


def _row_mean(series_list, index):
    if not series_list:
        return pd.Series(np.nan, index=index, dtype="float64")
    stacked = pd.concat(series_list, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _elite_defensive_duel_seasons_count(df):
    cols = _slot_cols(df, "Defensive duels won, %_s{k}")
    stacked = pd.concat(cols, axis=1)
    observed = stacked.notna().sum(axis=1)
    count = (stacked >= 70).sum(axis=1).astype("float64")
    return count.where(observed > 0)


def _final_third_entry_success_mean(df):
    acc = _slot_cols(df, "Accurate passes to final third, %_s{k}")
    vol = _slot_cols(df, "Passes to final third per 90_s{k}")
    products = [(v * a) / 100.0 for v, a in zip(vol, acc)]
    return _row_mean(products, df.index)


def _interception_share_of_defensive_actions_mean(df):
    inter = _slot_cols(df, "PAdj Interceptions_s{k}")
    succ = _slot_cols(df, "Successful defensive actions per 90_s{k}")
    ratios = []
    for i, s in zip(inter, succ):
        denom = s.where(s > 0)
        ratios.append(i / denom)
    return _row_mean(ratios, df.index)


def _market_valuation_momentum_trend_slope(df):
    starts = _slot_cols(df, "mv_season_start_eur_s{k}")
    ends = _slot_cols(df, "mv_season_end_eur_s{k}")
    out = np.full(len(df), np.nan, dtype="float64")
    start_arr = [s.to_numpy(dtype="float64") for s in starts]
    end_arr = [e.to_numpy(dtype="float64") for e in ends]
    for row in range(len(df)):
        xs, ys = [], []
        for idx, k in enumerate(range(1, 6)):
            s_val = start_arr[idx][row]
            e_val = end_arr[idx][row]
            if np.isfinite(s_val) and np.isfinite(e_val) and s_val > 0 and e_val > 0:
                y = np.log(e_val / s_val)
                if np.isfinite(y):
                    xs.append(-float(k))
                    ys.append(float(y))
        if len(xs) >= 2:
            try:
                slope = np.polyfit(np.array(xs), np.array(ys), 1)[0]
                if np.isfinite(slope):
                    out[row] = slope
            except (np.linalg.LinAlgError, ValueError):
                out[row] = np.nan
    return pd.Series(out, index=df.index, dtype="float64")


def _availability_adjusted_minutes_mean(df):
    mins = _slot_cols(df, "minutes_s{k}")
    inj = _slot_cols(df, "inj_days_out_s{k}")
    adjusted = []
    for m, j in zip(mins, inj):
        factor = (1.0 - j / 365.0).clip(lower=0)
        adjusted.append(m * factor)
    return _row_mean(adjusted, df.index)


def _injury_spells_per_1000_minutes_mean(df):
    cnt = _slot_cols(df, "inj_count_s{k}")
    mins = _slot_cols(df, "minutes_s{k}")
    rates = []
    for c, m in zip(cnt, mins):
        denom = m.where(m > 0)
        rates.append(c / denom * 1000.0)
    return _row_mean(rates, df.index)


def _long_ball_share_mean(df):
    long_p = _slot_cols(df, "Long passes per 90_s{k}")
    passes = _slot_cols(df, "Passes per 90_s{k}")
    ratios = []
    for lp, p in zip(long_p, passes):
        denom = p.where(p > 0)
        ratios.append(lp / denom)
    return _row_mean(ratios, df.index)


def _defensive_action_success_density_mean(df):
    succ = _slot_cols(df, "Successful defensive actions per 90_s{k}")
    duels = _slot_cols(df, "Defensive duels per 90_s{k}")
    ratios = []
    for s, d in zip(succ, duels):
        denom = d.where(d > 0)
        ratios.append(s / denom)
    return _row_mean(ratios, df.index)


def _career_moves_per_year_s1(df):
    moves = _numeric_col(df, "tm_prior_move_count_s1")
    age = _numeric_col(df, "age_s1")
    years = (age - 16).where(age - 16 > 0)
    return moves / years


def _long_pass_accuracy_at_distance_mean(df):
    acc = _slot_cols(df, "Accurate long passes, %_s{k}")
    length = _slot_cols(df, "Average long pass length, m_s{k}")
    products = [(a / 100.0) * l for a, l in zip(acc, length)]
    return _row_mean(products, df.index)


def _competitive_standing_index_s1(df):
    club_tier = _numeric_col(df, "club_tier_s1")
    tier = _numeric_col(df, "tier_s1")
    return 0.5 * (club_tier - 1) / 3.0 + 0.5 * (tier - 1) / 7.0


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["elite_defensive_duel_seasons_count"] = _elite_defensive_duel_seasons_count(df)
    result["final_third_entry_success_mean"] = _final_third_entry_success_mean(df)
    result["interception_share_of_defensive_actions_mean"] = _interception_share_of_defensive_actions_mean(df)
    result["market_valuation_momentum_trend_slope"] = _market_valuation_momentum_trend_slope(df)
    result["availability_adjusted_minutes_mean"] = _availability_adjusted_minutes_mean(df)
    result["injury_spells_per_1000_minutes_mean"] = _injury_spells_per_1000_minutes_mean(df)
    result["long_ball_share_mean"] = _long_ball_share_mean(df)
    result["defensive_action_success_density_mean"] = _defensive_action_success_density_mean(df)
    result["career_moves_per_year_s1"] = _career_moves_per_year_s1(df)
    result["long_pass_accuracy_at_distance_mean"] = _long_pass_accuracy_at_distance_mean(df)
    result["competitive_standing_index_s1"] = _competitive_standing_index_s1(df)
    return result