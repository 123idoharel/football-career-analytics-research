def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _product_pct(df, a, b):
    return _num(df, a) * _num(df, b) / 100.0


def _ratio_positive(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _log_ratio_positive(start, end):
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    ratio = (end / start).where(valid).astype(float)
    return np.log(ratio)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # successful_crosses_per90
    if _has_columns(df, ["Crosses per 90", "Accurate crosses, %"]):
        out["successful_crosses_per90"] = _product_pct(
            df, "Crosses per 90", "Accurate crosses, %"
        )
    else:
        out["successful_crosses_per90"] = np.nan

    # successful_progressive_passes_per90
    if _has_columns(df, ["Progressive passes per 90", "Accurate progressive passes, %"]):
        out["successful_progressive_passes_per90"] = _product_pct(
            df, "Progressive passes per 90", "Accurate progressive passes, %"
        )
    else:
        out["successful_progressive_passes_per90"] = np.nan

    # successful_dribbles_per90
    if _has_columns(df, ["Dribbles per 90", "Successful dribbles, %"]):
        out["successful_dribbles_per90"] = _product_pct(
            df, "Dribbles per 90", "Successful dribbles, %"
        )
    else:
        out["successful_dribbles_per90"] = np.nan

    # defensive_duels_won_per90
    if _has_columns(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        out["defensive_duels_won_per90"] = _product_pct(
            df, "Defensive duels per 90", "Defensive duels won, %"
        )
    else:
        out["defensive_duels_won_per90"] = np.nan

    # log_valuation_momentum
    if _has_columns(df, ["mv_start_eur", "mv_end_eur"]):
        out["log_valuation_momentum"] = _log_ratio_positive(
            _num(df, "mv_start_eur"), _num(df, "mv_end_eur")
        )
    else:
        out["log_valuation_momentum"] = np.nan

    # goals_per_box_touch
    if _has_columns(df, ["Goals per 90", "Touches in box per 90"]):
        out["goals_per_box_touch"] = _ratio_positive(
            _num(df, "Goals per 90"), _num(df, "Touches in box per 90")
        )
    else:
        out["goals_per_box_touch"] = np.nan

    # shot_accuracy_gap_from_club_tier_mean
    if _has_columns(df, ["Shots on target, %", "club_tier"]):
        shots = _num(df, "Shots on target, %")
        tier_mean = shots.groupby(df["club_tier"]).transform("mean")
        out["shot_accuracy_gap_from_club_tier_mean"] = shots - tier_mean
    else:
        out["shot_accuracy_gap_from_club_tier_mean"] = np.nan

    # competitive_environment_rank
    if _has_columns(df, ["tier", "club_tier"]):
        out["competitive_environment_rank"] = (
            (_num(df, "tier") - 1) * 4 + _num(df, "club_tier")
        )
    else:
        out["competitive_environment_rank"] = np.nan

    return out