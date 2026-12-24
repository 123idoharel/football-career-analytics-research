def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _tier_pct_rank(df, value_col, group_col="tier"):
    values = _numeric_series(df, value_col)
    groups = df[group_col]
    ranked = values.groupby(groups).rank(pct=True)
    return ranked.reindex(df.index)


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _binary_flag(series, condition):
    out = condition.astype(float)
    return out.where(series.notna(), np.nan)


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    required = {
        "goals_per90_tier_pct_rank": ["Goals per 90", "tier"],
        "xa_per90_tier_pct_rank": ["xA per 90", "tier"],
        "box_touches_per90_tier_pct_rank": ["Touches in box per 90", "tier"],
        "shots_per_box_touch": ["Shots per 90", "Touches in box per 90"],
        "progressive_runs_per_dribble": ["Progressive runs per 90", "Dribbles per 90"],
        "header_threat_flag": ["Head goals per 90"],
        "long_injury_layoff_flag": ["inj_max_days"],
        "log_market_value_season_start": ["mv_season_start_eur"],
    }

    def has_cols(cols):
        return all(c in df.columns for c in cols)

    if has_cols(required["goals_per90_tier_pct_rank"]):
        out["goals_per90_tier_pct_rank"] = _tier_pct_rank(df, "Goals per 90")
    else:
        out["goals_per90_tier_pct_rank"] = np.nan

    if has_cols(required["xa_per90_tier_pct_rank"]):
        out["xa_per90_tier_pct_rank"] = _tier_pct_rank(df, "xA per 90")
    else:
        out["xa_per90_tier_pct_rank"] = np.nan

    if has_cols(required["box_touches_per90_tier_pct_rank"]):
        out["box_touches_per90_tier_pct_rank"] = _tier_pct_rank(df, "Touches in box per 90")
    else:
        out["box_touches_per90_tier_pct_rank"] = np.nan

    if has_cols(required["shots_per_box_touch"]):
        shots = _numeric_series(df, "Shots per 90")
        touches = _numeric_series(df, "Touches in box per 90")
        out["shots_per_box_touch"] = _safe_ratio(shots, touches)
    else:
        out["shots_per_box_touch"] = np.nan

    if has_cols(required["progressive_runs_per_dribble"]):
        runs = _numeric_series(df, "Progressive runs per 90")
        dribbles = _numeric_series(df, "Dribbles per 90")
        out["progressive_runs_per_dribble"] = _safe_ratio(runs, dribbles)
    else:
        out["progressive_runs_per_dribble"] = np.nan

    if has_cols(required["header_threat_flag"]):
        head = _numeric_series(df, "Head goals per 90")
        out["header_threat_flag"] = _binary_flag(head, head > 0)
    else:
        out["header_threat_flag"] = np.nan

    if has_cols(required["long_injury_layoff_flag"]):
        inj = _numeric_series(df, "inj_max_days")
        out["long_injury_layoff_flag"] = _binary_flag(inj, inj >= 28)
    else:
        out["long_injury_layoff_flag"] = np.nan

    if has_cols(required["log_market_value_season_start"]):
        mv = _numeric_series(df, "mv_season_start_eur")
        mv_valid = mv.where(mv > -1)
        out["log_market_value_season_start"] = np.log1p(mv_valid)
    else:
        out["log_market_value_season_start"] = np.nan

    out = out.astype(float)
    out.index = index
    return out