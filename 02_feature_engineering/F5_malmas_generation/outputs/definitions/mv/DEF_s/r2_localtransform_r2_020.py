def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _offensive_duels_won_per_90(df):
    per90 = _numeric_column(df, "Offensive duels per 90")
    won_pct = _numeric_column(df, "Offensive duels won, %")
    return per90 * won_pct / 100.0


def _progressive_carry_share(df):
    runs = _numeric_column(df, "Progressive runs per 90")
    passes = _numeric_column(df, "Progressive passes per 90")
    total = runs + passes
    return _safe_divide(runs, total)


def _aerial_share_of_duels(df):
    aerial = _numeric_column(df, "Aerial duels per 90")
    duels = _numeric_column(df, "Duels per 90")
    return _safe_divide(aerial, duels)


def _foul_rate_per_defensive_duel(df):
    fouls = _numeric_column(df, "Fouls per 90")
    def_duels = _numeric_column(df, "Defensive duels per 90")
    return _safe_divide(fouls, def_duels)


def _deep_cross_share(df):
    deep = _numeric_column(df, "Deep completed crosses per 90")
    crosses = _numeric_column(df, "Crosses per 90")
    return _safe_divide(deep, crosses)


def _completed_forward_passes_per_90(df):
    fwd = _numeric_column(df, "Forward passes per 90")
    acc_pct = _numeric_column(df, "Accurate forward passes, %")
    return fwd * acc_pct / 100.0


def _defensive_duels_won_per_90(df):
    def_duels = _numeric_column(df, "Defensive duels per 90")
    won_pct = _numeric_column(df, "Defensive duels won, %")
    return def_duels * won_pct / 100.0


def _header_share_of_goals(df):
    head = _numeric_column(df, "Head goals per 90")
    goals = _numeric_column(df, "Goals per 90")
    return _safe_divide(head, goals)


def derive_features(df):
    feature_specs = [
        ("offensive_duels_won_per_90",
         ["Offensive duels per 90", "Offensive duels won, %"],
         _offensive_duels_won_per_90),
        ("progressive_carry_share",
         ["Progressive runs per 90", "Progressive passes per 90"],
         _progressive_carry_share),
        ("aerial_share_of_duels",
         ["Aerial duels per 90", "Duels per 90"],
         _aerial_share_of_duels),
        ("foul_rate_per_defensive_duel",
         ["Fouls per 90", "Defensive duels per 90"],
         _foul_rate_per_defensive_duel),
        ("deep_cross_share",
         ["Deep completed crosses per 90", "Crosses per 90"],
         _deep_cross_share),
        ("completed_forward_passes_per_90",
         ["Forward passes per 90", "Accurate forward passes, %"],
         _completed_forward_passes_per_90),
        ("defensive_duels_won_per_90",
         ["Defensive duels per 90", "Defensive duels won, %"],
         _defensive_duels_won_per_90),
        ("header_share_of_goals",
         ["Head goals per 90", "Goals per 90"],
         _header_share_of_goals),
    ]

    out = pd.DataFrame(index=df.index)

    for name, required_cols, func in feature_specs:
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            out[name] = np.nan
            continue
        out[name] = func(df).astype(float)

    return out