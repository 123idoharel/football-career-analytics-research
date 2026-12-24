def _get_numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get_group_key(df, col):
    if col in df.columns:
        return df[col]
    return pd.Series(np.nan, index=df.index, dtype="object")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _xg_deviation_within_club_tier(df):
    xg = _get_numeric_column(df, "xG per 90")
    tier = _get_group_key(df, "club_tier")
    group_mean = xg.groupby(tier).transform("mean")
    result = xg - group_mean
    return result.where(xg.notna())


def _xa_minus_xg_per90(df):
    xa = _get_numeric_column(df, "xA per 90")
    xg = _get_numeric_column(df, "xG per 90")
    return xa - xg


def _mv_end_pct_rank_within_club_tier(df):
    mv = _get_numeric_column(df, "mv_end_eur")
    tier = _get_group_key(df, "club_tier")
    ranks = mv.groupby(tier).rank(pct=True)
    return ranks.where(mv.notna())


def _elite_attacking_output_flag(df):
    actions = _get_numeric_column(df, "Successful attacking actions per 90")
    tier = _get_group_key(df, "tier")
    p90 = actions.groupby(tier).transform(lambda s: s.quantile(0.9))
    flag = (actions >= p90).astype("float64")
    invalid = actions.isna() | p90.isna()
    return flag.where(~invalid, np.nan)


def _injury_burden_concentration(df):
    max_days = _get_numeric_column(df, "inj_max_days")
    days_out = _get_numeric_column(df, "inj_days_out")
    return _safe_divide(max_days, days_out)


def _progressive_runs_per_dribble(df):
    runs = _get_numeric_column(df, "Progressive runs per 90")
    dribbles = _get_numeric_column(df, "Dribbles per 90")
    return _safe_divide(runs, dribbles)


def _defensive_duels_won_per_90(df):
    duels = _get_numeric_column(df, "Defensive duels per 90")
    won_pct = _get_numeric_column(df, "Defensive duels won, %")
    return duels * won_pct / 100.0


def build_derived_features(df):
    features = {
        "xg_per90_deviation_within_club_tier": _xg_deviation_within_club_tier(df),
        "xa_minus_xg_per90": _xa_minus_xg_per90(df),
        "mv_end_pct_rank_within_club_tier": _mv_end_pct_rank_within_club_tier(df),
        "elite_attacking_output_flag": _elite_attacking_output_flag(df),
        "injury_burden_concentration": _injury_burden_concentration(df),
        "progressive_runs_per_dribble": _progressive_runs_per_dribble(df),
        "defensive_duels_won_per_90": _defensive_duels_won_per_90(df),
    }
    return pd.DataFrame(features, index=df.index)