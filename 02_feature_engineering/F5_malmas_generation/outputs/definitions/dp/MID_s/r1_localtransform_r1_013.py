def _require_columns(df, columns):
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base_columns: {missing}")


def _numeric(df, column):
    return pd.to_numeric(df[column], errors="coerce")


def _safe_ratio(numerator, denominator):
    guarded = denominator.where(denominator > 0)
    return numerator / guarded


def _group_pct_rank(values, groups):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    mask = values.notna() & groups.notna()
    if mask.any():
        out.loc[mask] = values.loc[mask].groupby(groups.loc[mask]).rank(pct=True)
    return out


def build_derived_features(df):
    _require_columns(
        df,
        [
            "mv_season_start_eur",
            "xA per 90",
            "tier",
            "Key passes per 90",
            "Long passes per 90",
            "Passes per 90",
            "Offensive duels per 90",
            "Offensive duels won, %",
            "Defensive duels per 90",
            "Defensive duels won, %",
            "Dribbles per 90",
            "Successful dribbles, %",
            "Progressive runs per 90",
            "Yellow cards per 90",
            "Fouls per 90",
        ],
    )

    xa = _numeric(df, "xA per 90")
    key_passes = _numeric(df, "Key passes per 90")
    long_passes = _numeric(df, "Long passes per 90")
    passes = _numeric(df, "Passes per 90")
    off_duels = _numeric(df, "Offensive duels per 90")
    off_duels_pct = _numeric(df, "Offensive duels won, %")
    def_duels = _numeric(df, "Defensive duels per 90")
    def_duels_pct = _numeric(df, "Defensive duels won, %")
    dribbles = _numeric(df, "Dribbles per 90")
    dribbles_pct = _numeric(df, "Successful dribbles, %")
    prog_runs = _numeric(df, "Progressive runs per 90")
    yellows = _numeric(df, "Yellow cards per 90")
    fouls = _numeric(df, "Fouls per 90")
    mv = _numeric(df, "mv_season_start_eur")
    tier = df["tier"]

    mv_valid = mv.where(mv > 0)
    log_mv = np.log(mv_valid)
    mv_rank = _group_pct_rank(log_mv, tier)
    xa_rank = _group_pct_rank(xa, tier)
    valuation_gap = mv_rank - xa_rank

    xa_per_key_pass = _safe_ratio(xa, key_passes)
    long_pass_share = _safe_ratio(long_passes, passes)
    offensive_duels_won = off_duels * (off_duels_pct / 100.0)
    defensive_duels_won = def_duels * (def_duels_pct / 100.0)
    successful_dribbles = dribbles * (dribbles_pct / 100.0)
    prog_runs_rank = _group_pct_rank(prog_runs, tier)
    cards_per_foul = _safe_ratio(yellows, fouls)

    result = pd.DataFrame(
        {
            "valuation_minus_creation_pct_gap": valuation_gap,
            "xA_per_key_pass": xa_per_key_pass,
            "long_pass_share": long_pass_share,
            "offensive_duels_won_per_90": offensive_duels_won,
            "defensive_duels_won_per_90": defensive_duels_won,
            "successful_dribbles_per_90": successful_dribbles,
            "progressive_runs_pct_rank_within_tier": prog_runs_rank,
            "cards_per_foul_committed": cards_per_foul,
        },
        index=df.index,
    )
    return result