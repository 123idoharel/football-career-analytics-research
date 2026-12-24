def _numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numer, denom):
    denom = denom.astype("float64")
    result = numer.astype("float64") / denom
    return result.where(denom > 0)


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # league_tier_step
    if _has_columns(df, ["tier_d", "tier"]):
        out["league_tier_step"] = _numeric(df, "tier_d") - _numeric(df, "tier")
    else:
        out["league_tier_step"] = _nan_series(df)

    # xa_per_key_pass
    if _has_columns(df, ["xA per 90", "Key passes per 90"]):
        out["xa_per_key_pass"] = _safe_ratio(
            _numeric(df, "xA per 90"), _numeric(df, "Key passes per 90")
        )
    else:
        out["xa_per_key_pass"] = _nan_series(df)

    # progressive_pass_share
    if _has_columns(df, ["Progressive passes per 90", "Passes per 90"]):
        out["progressive_pass_share"] = _safe_ratio(
            _numeric(df, "Progressive passes per 90"), _numeric(df, "Passes per 90")
        )
    else:
        out["progressive_pass_share"] = _nan_series(df)

    # xa_within_tier_pct_rank
    # Note: no position column is among base_columns, so ranking is within tier only.
    if _has_columns(df, ["xA per 90", "tier"]):
        xa = _numeric(df, "xA per 90")
        tier = df["tier"]
        ranks = xa.groupby(tier).rank(pct=True)
        out["xa_within_tier_pct_rank"] = ranks.where(xa.notna())
    else:
        out["xa_within_tier_pct_rank"] = _nan_series(df)

    # defensive_duels_won_per_90
    if _has_columns(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        out["defensive_duels_won_per_90"] = (
            _numeric(df, "Defensive duels per 90")
            * _numeric(df, "Defensive duels won, %")
            / 100.0
        )
    else:
        out["defensive_duels_won_per_90"] = _nan_series(df)

    # club_tier_step
    if _has_columns(df, ["club_tier_d", "club_tier"]):
        out["club_tier_step"] = _numeric(df, "club_tier_d") - _numeric(df, "club_tier")
    else:
        out["club_tier_step"] = _nan_series(df)

    # minutes_per_appearance
    if _has_columns(df, ["minutes", "matches"]):
        out["minutes_per_appearance"] = _safe_ratio(
            _numeric(df, "minutes"), _numeric(df, "matches")
        )
    else:
        out["minutes_per_appearance"] = _nan_series(df)

    # injury_days_per_appearance
    if _has_columns(df, ["inj_days_out", "matches"]):
        out["injury_days_per_appearance"] = _safe_ratio(
            _numeric(df, "inj_days_out"), _numeric(df, "matches")
        )
    else:
        out["injury_days_per_appearance"] = _nan_series(df)

    # log_market_value_per_expected_goal_involvement
    if _has_columns(df, ["mv_pre_transfer_eur", "xG per 90", "xA per 90"]):
        mv = _numeric(df, "mv_pre_transfer_eur")
        involvement = _numeric(df, "xG per 90") + _numeric(df, "xA per 90")
        log_mv = pd.Series(np.log1p(mv.clip(lower=0)), index=df.index, dtype="float64")
        out["log_market_value_per_expected_goal_involvement"] = _safe_ratio(
            log_mv, involvement
        )
    else:
        out["log_market_value_per_expected_goal_involvement"] = _nan_series(df)

    # fouls_drawn_to_committed_ratio
    if _has_columns(df, ["Fouls suffered per 90", "Fouls per 90"]):
        out["fouls_drawn_to_committed_ratio"] = _safe_ratio(
            _numeric(df, "Fouls suffered per 90"), _numeric(df, "Fouls per 90")
        )
    else:
        out["fouls_drawn_to_committed_ratio"] = _nan_series(df)

    return out