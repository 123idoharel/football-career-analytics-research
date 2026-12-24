def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _zscore_within_group(values, groups):
    grouped = values.groupby(groups)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    std = std.where(std > 0)
    return (values - mean) / std


def _pct_rank_within_group(values, groups):
    return values.groupby(groups).rank(pct=True)


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # def_duel_win_z_within_tier
    name = "def_duel_win_z_within_tier"
    cols = ["tier", "Defensive duels won, %"]
    if _has_columns(df, cols):
        vals = _to_num(df, "Defensive duels won, %")
        out[name] = _zscore_within_group(vals, df["tier"])
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # def_action_pct_rank_within_club_tier
    name = "def_action_pct_rank_within_club_tier"
    cols = ["club_tier", "Successful defensive actions per 90"]
    if _has_columns(df, cols):
        vals = _to_num(df, "Successful defensive actions per 90")
        out[name] = _pct_rank_within_group(vals, df["club_tier"])
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # progressive_pass_share
    name = "progressive_pass_share"
    cols = ["Progressive passes per 90", "Passes per 90"]
    if _has_columns(df, cols):
        out[name] = _safe_divide(
            _to_num(df, "Progressive passes per 90"),
            _to_num(df, "Passes per 90"),
        )
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # final_third_entry_volume_quality
    name = "final_third_entry_volume_quality"
    cols = ["Accurate passes to final third, %", "Passes to final third per 90"]
    if _has_columns(df, cols):
        out[name] = _to_num(df, "Passes to final third per 90") * (
            _to_num(df, "Accurate passes to final third, %") / 100.0
        )
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # foul_rate_per_defensive_duel
    name = "foul_rate_per_defensive_duel"
    cols = ["Fouls per 90", "Defensive duels per 90"]
    if _has_columns(df, cols):
        out[name] = _safe_divide(
            _to_num(df, "Fouls per 90"),
            _to_num(df, "Defensive duels per 90"),
        )
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # minutes_per_appearance
    name = "minutes_per_appearance"
    cols = ["minutes", "matches"]
    if _has_columns(df, cols):
        out[name] = _safe_divide(_to_num(df, "minutes"), _to_num(df, "matches"))
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # injury_concentration_ratio
    name = "injury_concentration_ratio"
    cols = ["inj_max_days", "inj_days_out"]
    if _has_columns(df, cols):
        out[name] = _safe_divide(
            _to_num(df, "inj_max_days"),
            _to_num(df, "inj_days_out"),
        )
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # season_market_value_growth
    name = "season_market_value_growth"
    cols = ["mv_start_eur", "mv_end_eur"]
    if _has_columns(df, cols):
        start = _to_num(df, "mv_start_eur")
        end = _to_num(df, "mv_end_eur")
        out[name] = _safe_divide(end - start, start)
    else:
        out[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    return out