def _norm_key(s):
    return "".join(ch for ch in str(s).lower() if ch.isalnum())


def _find_col(df, tokens, slot=None, exclude=()):
    for c in df.columns:
        n = _norm_key(c)
        if slot is not None and not n.endswith(f"s{slot}"):
            continue
        if all(t in n for t in tokens) and not any(e in n for e in exclude):
            return c
    return None


def _series_from(df, tokens, slot=None, exclude=()):
    col = _find_col(df, tokens, slot=slot, exclude=exclude)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _slot_matrix(df, tokens, slots, exclude=()):
    arrays = [
        _series_from(df, tokens, slot=k, exclude=exclude).to_numpy(dtype=float)
        for k in slots
    ]
    return np.column_stack(arrays)


def _recency_weighted_mean(df, tokens, exclude=()):
    vals = _slot_matrix(df, tokens, range(1, 6), exclude=exclude)
    weights = np.array([0.6 ** (k - 1) for k in range(1, 6)], dtype=float)
    obs = ~np.isnan(vals)
    w = np.where(obs, weights[None, :], 0.0)
    filled = np.where(obs, vals, 0.0)
    num = (filled * w).sum(axis=1)
    den = w.sum(axis=1)
    den_safe = np.where(den > 0, den, 1.0)
    out = np.where(den > 0, num / den_safe, np.nan)
    return pd.Series(out, index=df.index, dtype="float64")


def _conceded_cv(df, tokens, exclude=()):
    vals = _slot_matrix(df, tokens, range(1, 6), exclude=exclude)
    obs = ~np.isnan(vals)
    cnt = obs.sum(axis=1).astype(float)
    filled = np.where(obs, vals, 0.0)
    s = filled.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)
    m = np.where(cnt > 0, s / cnt_safe, np.nan)
    m_fill = np.where(np.isnan(m), 0.0, m)
    sq = np.where(obs, (vals - m_fill[:, None]) ** 2, 0.0).sum(axis=1)
    sd = np.sqrt(sq / cnt_safe)
    valid = (cnt >= 2) & (m_fill > 0)
    m_safe = np.where(valid, m_fill, 1.0)
    out = np.where(valid, sd / m_safe, np.nan)
    return pd.Series(out, index=df.index, dtype="float64")


def _long_pass_shift(df, tokens, exclude=()):
    s1 = _series_from(df, tokens, slot=1, exclude=exclude).to_numpy(dtype=float)
    older = _slot_matrix(df, tokens, range(2, 6), exclude=exclude)
    obs = ~np.isnan(older)
    cnt = obs.sum(axis=1).astype(float)
    filled = np.where(obs, older, 0.0)
    s = filled.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)
    hist_mean = np.where(cnt > 0, s / cnt_safe, np.nan)
    valid = (~np.isnan(s1)) & (cnt > 0)
    out = np.where(valid, s1 - hist_mean, np.nan)
    return pd.Series(out, index=df.index, dtype="float64")


def derive_goalkeeper_features(df):
    result = pd.DataFrame(index=df.index)

    mv_pre = _series_from(df, ["mvpre", "transfer"]).to_numpy(dtype=float)
    mv_s1 = _series_from(df, ["mvseason", "start"], slot=1).to_numpy(dtype=float)
    mv_valid = (~np.isnan(mv_pre)) & (~np.isnan(mv_s1)) & (mv_s1 > 0)
    mv_s1_safe = np.where(mv_valid, mv_s1, 1.0)
    result["market_value_momentum_pre_transfer_vs_s1_start"] = pd.Series(
        np.where(mv_valid, mv_pre / mv_s1_safe, np.nan),
        index=df.index,
        dtype="float64",
    )

    result["save_rate_recency_weighted_mean"] = _recency_weighted_mean(
        df, ["saverate"]
    )
    result["xg_against_recency_weighted_mean"] = _recency_weighted_mean(
        df, ["xg", "against", "per90"]
    )
    result["exits_per_90_recency_weighted_mean"] = _recency_weighted_mean(
        df, ["exit", "per90"]
    )

    short_acc = _series_from(
        df, ["accurate", "short"], slot=1
    ).to_numpy(dtype=float)
    long_acc = _series_from(
        df, ["accurate", "long", "pass"], slot=1, exclude=["short"]
    ).to_numpy(dtype=float)
    gap_valid = (~np.isnan(short_acc)) & (~np.isnan(long_acc))
    result["build_up_accuracy_gap_s1"] = pd.Series(
        np.where(gap_valid, short_acc - long_acc, np.nan),
        index=df.index,
        dtype="float64",
    )

    result["conceded_goals_consistency_cv"] = _conceded_cv(
        df, ["conceded", "goal", "per90"]
    )

    result["long_pass_length_recent_vs_history"] = _long_pass_shift(
        df, ["average", "long", "pass", "length"]
    )

    age_s1 = _series_from(df, ["age"], slot=1)
    result["age_at_transfer_distance_from_gk_peak"] = (age_s1 + 1 - 29).abs()

    return result