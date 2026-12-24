def _require_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required base_columns: {missing}")


def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numerator, denominator):
    # Denominators that are non-positive or missing yield NaN without
    # triggering division-by-zero warnings.
    positive_denominator = denominator.where(denominator > 0)
    return numerator / positive_denominator


def build_derived_features(df):
    required_columns = [
        "Shot assists per 90",
        "Passes to penalty area per 90",
        "Accurate passes to penalty area, %",
        "inj_days_out",
        "minutes",
        "Penalties taken",
        "Crosses from left flank per 90",
        "Crosses from right flank per 90",
        "Defensive duels per 90",
        "Defensive duels won, %",
        "Vertical passes per 90",
        "Forward passes per 90",
        "Dribbles per 90",
        "tier",
    ]
    _require_columns(df, required_columns)

    out = pd.DataFrame(index=df.index)

    shot_assists = _to_numeric(df, "Shot assists per 90")
    box_passes = _to_numeric(df, "Passes to penalty area per 90")
    box_accuracy = _to_numeric(df, "Accurate passes to penalty area, %")
    out["shot_assists_per_box_pass"] = _safe_ratio(shot_assists, box_passes)

    out["successful_box_passes_per90"] = box_passes * box_accuracy / 100

    inj_days = _to_numeric(df, "inj_days_out")
    minutes = _to_numeric(df, "minutes")
    out["injury_days_per_1000_minutes"] = _safe_ratio(inj_days, minutes) * 1000

    penalties = _to_numeric(df, "Penalties taken")
    out["penalty_taker_flag"] = (penalties > 0).astype(float).where(penalties.notna())

    left_cross = _to_numeric(df, "Crosses from left flank per 90")
    right_cross = _to_numeric(df, "Crosses from right flank per 90")
    total_cross = left_cross + right_cross
    out["wing_crossing_balance"] = (left_cross - right_cross) / total_cross.where(total_cross > 0)

    duels = _to_numeric(df, "Defensive duels per 90")
    duel_won_pct = _to_numeric(df, "Defensive duels won, %")
    out["defensive_duels_won_per90"] = duels * duel_won_pct / 100

    vertical = _to_numeric(df, "Vertical passes per 90")
    forward = _to_numeric(df, "Forward passes per 90")
    out["vertical_share_of_forward_passes"] = _safe_ratio(vertical, forward)

    dribbles = _to_numeric(df, "Dribbles per 90")
    tier = df["tier"]
    tier_threshold = dribbles.groupby(tier).transform(lambda s: s.quantile(0.95))
    valid = dribbles.notna() & tier_threshold.notna()
    outlier = (dribbles > tier_threshold).astype(float)
    out["dribble_volume_outlier_flag"] = outlier.where(valid)

    return out