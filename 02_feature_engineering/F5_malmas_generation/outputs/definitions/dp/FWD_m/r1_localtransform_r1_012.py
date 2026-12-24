SLOTS = [1, 2, 3, 4, 5]


def _slot_cols(base):
    return [f"{base}_s{k}" for k in SLOTS]


def _slot_matrix(df, base):
    """Return a float DataFrame with columns s1..s5 for a base feature.
    Missing source columns are represented as all-NaN columns."""
    out = pd.DataFrame(index=df.index)
    for k, col in zip(SLOTS, _slot_cols(base)):
        if col in df.columns:
            out[f"s{k}"] = pd.to_numeric(df[col], errors="coerce").astype(float)
        else:
            out[f"s{k}"] = np.nan
    return out


def _pair_mean_product_over_100(df, base_a, base_b):
    A = _slot_matrix(df, base_a)
    B = _slot_matrix(df, base_b)
    valid = A.notna() & B.notna()
    prod = (A * B / 100.0).where(valid)
    return prod.mean(axis=1)


def _feat_xa_trajectory(df):
    M = _slot_matrix(df, "xA per 90")
    cur = M["s1"]
    older = M[["s2", "s3", "s4", "s5"]]
    n_older = older.notna().sum(axis=1)
    older_mean = older.mean(axis=1)
    return (cur - older_mean).where(cur.notna() & (n_older > 0))


def _feat_minutes_share(df):
    M = _slot_matrix(df, "minutes")
    observed = M.notna().sum(axis=1)
    qualifying = (M >= 1000).sum(axis=1)
    return (qualifying / observed).where(observed > 0)


def _feat_progressive_runs(df):
    M = _slot_matrix(df, "Progressive runs per 90")
    cur = M["s1"]
    older = M[["s2", "s3", "s4", "s5"]]
    n_older = older.notna().sum(axis=1)
    older_mean = older.mean(axis=1)
    return (cur - older_mean).where(cur.notna() & (n_older > 0))


def _feat_completed_box_passes(df):
    return _pair_mean_product_over_100(
        df,
        "Passes to penalty area per 90",
        "Accurate passes to penalty area, %",
    )


def _feat_penalty_goal_dependence(df):
    G = _slot_matrix(df, "Goals per 90")
    NP = _slot_matrix(df, "Non-penalty goals per 90")
    valid = G.notna() & NP.notna() & (G > 0)
    ratio = ((G - NP) / G.where(valid)).where(valid)
    return ratio.mean(axis=1)


def _feat_head_goal_share(df):
    H = _slot_matrix(df, "Head goals per 90")
    G = _slot_matrix(df, "Goals per 90")
    valid = G.notna() & H.notna() & (G > 0)
    ratio = (H / G.where(valid)).where(valid)
    return ratio.mean(axis=1)


def _feat_touches_in_box_cv(df):
    M = _slot_matrix(df, "Touches in box per 90")
    mean = M.mean(axis=1)
    sd = M.std(axis=1, ddof=1)
    return (sd / mean.where(mean > 0)).where(mean > 0)


def _feat_offensive_duel_win_volume(df):
    return _pair_mean_product_over_100(
        df,
        "Offensive duels per 90",
        "Offensive duels won, %",
    )


def derive_features(df):
    specs = [
        (
            "xa_trajectory_recent_vs_history",
            _slot_cols("xA per 90"),
            _feat_xa_trajectory,
        ),
        (
            "minutes_share_seasons_1000plus",
            _slot_cols("minutes"),
            _feat_minutes_share,
        ),
        (
            "progressive_runs_recent_vs_history",
            _slot_cols("Progressive runs per 90"),
            _feat_progressive_runs,
        ),
        (
            "completed_box_passes_per90_mean",
            _slot_cols("Passes to penalty area per 90")
            + _slot_cols("Accurate passes to penalty area, %"),
            _feat_completed_box_passes,
        ),
        (
            "penalty_goal_dependence_mean",
            _slot_cols("Goals per 90")
            + _slot_cols("Non-penalty goals per 90"),
            _feat_penalty_goal_dependence,
        ),
        (
            "head_goal_share_mean",
            _slot_cols("Head goals per 90")
            + _slot_cols("Goals per 90"),
            _feat_head_goal_share,
        ),
        (
            "touches_in_box_cv",
            _slot_cols("Touches in box per 90"),
            _feat_touches_in_box_cv,
        ),
        (
            "offensive_duel_win_volume_mean",
            _slot_cols("Offensive duels per 90")
            + _slot_cols("Offensive duels won, %"),
            _feat_offensive_duel_win_volume,
        ),
    ]

    result = pd.DataFrame(index=df.index)
    for name, required, fn in specs:
        missing = [c for c in required if c not in df.columns]
        if missing:
            result[name] = pd.Series(np.nan, index=df.index, dtype=float)
        else:
            result[name] = fn(df).astype(float)
    return result