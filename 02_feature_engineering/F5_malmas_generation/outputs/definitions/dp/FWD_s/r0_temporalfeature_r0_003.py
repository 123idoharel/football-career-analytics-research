def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _safe_difference(a, b):
    return a - b


def _safe_log_change(later, earlier):
    later_pos = later.where(later > 0)
    earlier_pos = earlier.where(earlier > 0)
    return np.log(later_pos) - np.log(earlier_pos)


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # tier_step_down
    if _has_columns(df, ["tier", "tier_d"]):
        out["tier_step_down"] = _safe_difference(
            _numeric_column(df, "tier_d"), _numeric_column(df, "tier")
        )
    else:
        out["tier_step_down"] = np.nan

    # goals_minus_xg_per_90
    if _has_columns(df, ["Goals per 90", "xG per 90"]):
        out["goals_minus_xg_per_90"] = _safe_difference(
            _numeric_column(df, "Goals per 90"), _numeric_column(df, "xG per 90")
        )
    else:
        out["goals_minus_xg_per_90"] = np.nan

    # assists_minus_xa_per_90
    if _has_columns(df, ["Assists per 90", "xA per 90"]):
        out["assists_minus_xa_per_90"] = _safe_difference(
            _numeric_column(df, "Assists per 90"), _numeric_column(df, "xA per 90")
        )
    else:
        out["assists_minus_xa_per_90"] = np.nan

    # injury_days_per_spell
    if _has_columns(df, ["inj_days_out", "inj_count"]):
        out["injury_days_per_spell"] = _safe_ratio(
            _numeric_column(df, "inj_days_out"), _numeric_column(df, "inj_count")
        ).where(_numeric_column(df, "inj_count") > 0)
    else:
        out["injury_days_per_spell"] = np.nan

    # minutes_per_appearance
    if _has_columns(df, ["minutes", "matches"]):
        out["minutes_per_appearance"] = _safe_ratio(
            _numeric_column(df, "minutes"), _numeric_column(df, "matches")
        )
    else:
        out["minutes_per_appearance"] = np.nan

    # xg_per_shot
    if _has_columns(df, ["xG per 90", "Shots per 90"]):
        out["xg_per_shot"] = _safe_ratio(
            _numeric_column(df, "xG per 90"), _numeric_column(df, "Shots per 90")
        )
    else:
        out["xg_per_shot"] = np.nan

    # progressive_pass_share
    if _has_columns(df, ["Progressive passes per 90", "Passes per 90"]):
        out["progressive_pass_share"] = _safe_ratio(
            _numeric_column(df, "Progressive passes per 90"),
            _numeric_column(df, "Passes per 90"),
        )
    else:
        out["progressive_pass_share"] = np.nan

    # club_tier_step
    if _has_columns(df, ["club_tier", "club_tier_d"]):
        out["club_tier_step"] = _safe_difference(
            _numeric_column(df, "club_tier_d"), _numeric_column(df, "club_tier")
        )
    else:
        out["club_tier_step"] = np.nan

    # log_valuation_momentum
    if _has_columns(df, ["mv_season_start_eur", "mv_pre_transfer_eur"]):
        out["log_valuation_momentum"] = _safe_log_change(
            _numeric_column(df, "mv_pre_transfer_eur"),
            _numeric_column(df, "mv_season_start_eur"),
        )
    else:
        out["log_valuation_momentum"] = np.nan

    # non_penalty_goal_share
    if _has_columns(df, ["Non-penalty goals per 90", "Goals per 90"]):
        out["non_penalty_goal_share"] = _safe_ratio(
            _numeric_column(df, "Non-penalty goals per 90"),
            _numeric_column(df, "Goals per 90"),
        )
    else:
        out["non_penalty_goal_share"] = np.nan

    return out