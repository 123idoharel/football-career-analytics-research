_BASE_COLS = [
    "Defensive duels won, %_s{k}",
    "Accurate passes to final third, %_s{k}",
    "Passes to final third per 90_s{k}",
    "PAdj Interceptions_s{k}",
    "Successful defensive actions per 90_s{k}",
    "mv_season_start_eur_s{k}",
    "mv_season_end_eur_s{k}",
    "minutes_s{k}",
    "inj_days_out_s{k}",
    "inj_count_s{k}",
    "Long passes per 90_s{k}",
    "Passes per 90_s{k}",
    "Defensive duels per 90_s{k}",
    "Accurate long passes, %_s{k}",
    "Average long pass length, m_s{k}",
]


def _num(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get(df, template, k):
    return _num(df, template.format(k=k))


def _ratio(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _mean_of(frames, index):
    if not frames:
        return pd.Series(np.nan, index=index, dtype="float64")
    mat = pd.concat(frames, axis=1)
    return mat.mean(axis=1, skipna=True).astype("float64")


def _count_elite_defense(df):
    flags = []
    for k in range(1, 6):
        v = _get(df, "Defensive duels won, %_s{k}", k)
        flags.append(v)
    mat = pd.concat(flags, axis=1)
    observed = mat.notna().sum(axis=1)
    count = (mat >= 70).sum(axis=1).astype("float64")
    return count.where(observed > 0)


def _final_third_success(df):
    parts = []
    for k in range(1, 6):
        vol = _get(df, "Passes to final third per 90_s{k}", k)
        acc = _get(df, "Accurate passes to final third, %_s{k}", k)
        parts.append(vol * acc / 100.0)
    return _mean_of(parts, df.index)


def _interception_share(df):
    parts = []
    for k in range(1, 6):
        inter = _get(df, "PAdj Interceptions_s{k}", k)
        succ = _get(df, "Successful defensive actions per 90_s{k}", k)
        parts.append(_ratio(inter, succ))
    return _mean_of(parts, df.index)


def _mv_momentum_slope(df):
    out = np.full(len(df), np.nan, dtype="float64")
    starts = [_get(df, "mv_season_start_eur_s{k}", k).to_numpy() for k in range(1, 6)]
    ends = [_get(df, "mv_season_end_eur_s{k}", k).to_numpy() for k in range(1, 6)]
    for row in range(len(df)):
        xs, ys = [], []
        for idx in range(5):
            s_val = starts[idx][row]
            e_val = ends[idx][row]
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


def _availability_adjusted_minutes(df):
    parts = []
    for k in range(1, 6):
        m = _get(df, "minutes_s{k}", k)
        j = _get(df, "inj_days_out_s{k}", k)
        factor = (1.0 - j / 365.0).clip(lower=0.0)
        parts.append(m * factor)
    return _mean_of(parts, df.index)


def _injury_spells_per_1000(df):
    parts = []
    for k in range(1, 6):
        c = _get(df, "inj_count_s{k}", k)
        m = _get(df, "minutes_s{k}", k)
        parts.append(_ratio(c, m) * 1000.0)
    return _mean_of(parts, df.index)


def _long_ball_share(df):
    parts = []
    for k in range(1, 6):
        lp = _get(df, "Long passes per 90_s{k}", k)
        p = _get(df, "Passes per 90_s{k}", k)
        parts.append(_ratio(lp, p))
    return _mean_of(parts, df.index)


def _defensive_success_density(df):
    parts = []
    for k in range(1, 6):
        s = _get(df, "Successful defensive actions per 90_s{k}", k)
        d = _get(df, "Defensive duels per 90_s{k}", k)
        parts.append(_ratio(s, d))
    return _mean_of(parts, df.index)


def _career_moves_per_year(df):
    moves = _num(df, "tm_prior_move_count_s1")
    age = _num(df, "age_s1")
    years = age - 16
    years = years.where(years > 0)
    return moves / years


def _long_pass_accuracy_distance(df):
    parts = []
    for k in range(1, 6):
        a = _get(df, "Accurate long passes, %_s{k}", k)
        l = _get(df, "Average long pass length, m_s{k}", k)
        parts.append((a / 100.0) * l)
    return _mean_of(parts, df.index)


def _competitive_standing(df):
    club_tier = _num(df, "club_tier_s1")
    tier = _num(df, "tier_s1")
    return 0.5 * (club_tier - 1.0) / 3.0 + 0.5 * (tier - 1.0) / 7.0


def compute_derived_features(df):
    feats = {
        "elite_defensive_duel_seasons_count": _count_elite_defense(df),
        "final_third_entry_success_mean": _final_third_success(df),
        "interception_share_of_defensive_actions_mean": _interception_share(df),
        "market_valuation_momentum_trend_slope": _mv_momentum_slope(df),
        "availability_adjusted_minutes_mean": _availability_adjusted_minutes(df),
        "injury_spells_per_1000_minutes_mean": _injury_spells_per_1000(df),
        "long_ball_share_mean": _long_ball_share(df),
        "defensive_action_success_density_mean": _defensive_success_density(df),
        "career_moves_per_year_s1": _career_moves_per_year(df),
        "long_pass_accuracy_at_distance_mean": _long_pass_accuracy_distance(df),
        "competitive_standing_index_s1": _competitive_standing(df),
    }
    return pd.DataFrame(feats, index=df.index)