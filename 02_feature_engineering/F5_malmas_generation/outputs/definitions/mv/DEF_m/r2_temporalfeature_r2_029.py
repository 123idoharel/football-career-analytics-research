def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slots(df, template):
    return [_col(df, template.format(k=k)) for k in range(1, 6)]


def _mean_across(series_list, index):
    if not series_list:
        return pd.Series(np.nan, index=index, dtype="float64")
    return pd.concat(series_list, axis=1).mean(axis=1, skipna=True).astype("float64")


def _elite_defensive_duel_seasons_count(df):
    stacked = pd.concat(_slots(df, "Defensive duels won, %_s{k}"), axis=1)
    observed = stacked.notna().sum(axis=1)
    count = (stacked >= 70).sum(axis=1).astype("float64")
    return count.where(observed > 0)


def _final_third_entry_success_mean(df):
    acc = _slots(df, "Accurate passes to final third, %_s{k}")
    vol = _slots(df, "Passes to final third per 90_s{k}")
    products = [(v * a) / 100.0 for v, a in zip(vol, acc)]
    return _mean_across(products, df.index)


def _interception_share_of_defensive_actions_mean(df):
    inter = _slots(df, "PAdj Interceptions_s{k}")
    succ = _slots(df, "Successful defensive actions per 90_s{k}")
    ratios = [i / s.where(s > 0) for i, s in zip(inter, succ)]
    return _mean_across(ratios, df.index)


def _market_valuation_momentum_trend_slope(df):
    starts = _slots(df, "mv_season_start_eur_s{k}").copy()
    ends = _slots(df, "mv_season_end_eur_s{k}").copy()
    out = np.full(len(df), np.nan, dtype="float64")
    s_arr = [s.to_numpy(dtype="float64") for s in starts]
    e_arr = [e.to_numpy(dtype="float64") for e in ends]
    for row in range(len(df)):
        xs, ys = [], []
        for idx in range(5):
            s_val = s_arr[idx][row]
            e_val = e_arr[idx][row]
            if np.isfinite(s_val) and np.isfinite(e_val) and s_val > 0 and e_val > 0:
                y = math.log(e_val / s_val)
                if np.isfinite(y):
                    xs.append(-float(idx + 1))
                    ys.append(float(y))
        if len(xs) >= 2:
            try:
                slope = float(np.polyfit(np.array(xs), np.array(ys), 1)[0])
                if np.isfinite(slope):
                    out[row] = slope
            except (np.linalg.LinAlgError, ValueError):
                pass
    return pd.Series(out, index=df.index, dtype="float64")


def _availability_adjusted_minutes_mean(df):
    mins = _slots(df, "minutes_s{k}")
    inj = _slots(df, "inj_days_out_s{k}")
    adjusted = [m * (1.0 - j / 365.0).clip(lower=0) for m, j in zip(mins, inj)]
    return _mean_across(adjusted, df.index)


def _injury_spells_per_1000_minutes_mean(df):
    cnt = _slots(df, "inj_count_s{k}")
    mins = _slots(df, "minutes_s{k}")
    rates = [c / m.where(m > 0) * 1000.0 for c, m in zip(cnt, mins)]
    return _mean_across(rates, df.index)


def _long_ball_share_mean(df):
    long_p = _slots(df, "Long passes per 90_s{k}")
    passes = _slots(df, "Passes per 90_s{k}")
    ratios = [lp / p.where(p > 0) for lp, p in zip(long_p, passes)]
    return _mean_across(ratios, df.index)


def _defensive_action_success_density_mean(df):
    succ = _slots(df, "Successful defensive actions per 90_s{k}")
    duels = _slots(df, "Defensive duels per 90_s{k}")
    ratios = [s / d.where(d > 0) for s, d in zip(succ, duels)]
    return _mean_across(ratios, df.index)


def _career_moves_per_year_s1(df):
    moves = _col(df, "tm_prior_move_count_s1")
    age = _col(df, "age_s1")
    years = (age - 16).where(age - 16 > 0)
    return moves / years


def _long_pass_accuracy_at_distance_mean(df):
    acc = _slots(df, "Accurate long passes, %_s{k}")
    length = _slots(df, "Average long pass length, m_s{k}")
    products = [(a / 100.0) * l for a, l in zip(acc, length)]
    return _mean_across(products, df.index)


def _competitive_standing_index_s1(df):
    club_tier = _col(df, "club_tier_s1")
    tier = _col(df, "tier_s1")
    return 0.5 * (club_tier - 1) / 3.0 + 0.5 * (tier - 1) / 7.0


def compute_derived_features(df):
    feats = {
        "elite_defensive_duel_seasons_count": _elite_defensive_duel_seasons_count(df),
        "final_third_entry_success_mean": _final_third_entry_success_mean(df),
        "interception_share_of_defensive_actions_mean": _interception_share_of_defensive_actions_mean(df),
        "market_valuation_momentum_trend_slope": _market_valuation_momentum_trend_slope(df),
        "availability_adjusted_minutes_mean": _availability_adjusted_minutes_mean(df),
        "injury_spells_per_1000_minutes_mean": _injury_spells_per_1000_minutes_mean(df),
        "long_ball_share_mean": _long_ball_share_mean(df),
        "defensive_action_success_density_mean": _defensive_action_success_density_mean(df),
        "career_moves_per_year_s1": _career_moves_per_year_s1(df),
        "long_pass_accuracy_at_distance_mean": _long_pass_accuracy_at_distance_mean(df),
        "competitive_standing_index_s1": _competitive_standing_index_s1(df),
    }
    return pd.DataFrame(feats, index=df.index)