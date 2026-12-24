def _safe_numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    # Mask non-positive or missing denominators before dividing so that no
    # division-by-zero occurs and the result is NaN where undefined.
    valid_den = denominator.where(denominator > 0)
    return numerator / valid_den


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _prevented_goals_to_xg_ratio_s1(df):
    cols = ["Prevented goals per 90_s1", "xG against per 90_s1"]
    values = [_safe_numeric_column(df, c) for c in cols]
    if any(v is None for v in values):
        return _nan_series(df.index)
    prevented, xg_against = values
    return _safe_divide(prevented, xg_against)


def _shot_stopping_efficiency_xg_s1(df):
    cols = ["xG against per 90_s1", "Conceded goals per 90_s1"]
    values = [_safe_numeric_column(df, c) for c in cols]
    if any(v is None for v in values):
        return _nan_series(df.index)
    xg_against, conceded = values
    return _safe_divide(xg_against - conceded, xg_against)


def _exits_share_of_defensive_workload_s1(df):
    cols = ["Exits per 90_s1", "Shots against per 90_s1"]
    values = [_safe_numeric_column(df, c) for c in cols]
    if any(v is None for v in values):
        return _nan_series(df.index)
    exits, shots_against = values
    return _safe_divide(exits, shots_against + exits)


def _vertical_pass_share_s1(df):
    cols = ["Vertical passes per 90_s1", "Passes per 90_s1"]
    values = [_safe_numeric_column(df, c) for c in cols]
    if any(v is None for v in values):
        return _nan_series(df.index)
    vertical, passes = values
    return _safe_divide(vertical, passes)


def _won_aerial_duels_per_90_s1(df):
    cols = ["Aerial duels per 90_s1", "Aerial duels won, %_s1"]
    values = [_safe_numeric_column(df, c) for c in cols]
    if any(v is None for v in values):
        return _nan_series(df.index)
    duels, won_pct = values
    return duels * won_pct / 100.0


def _paid_move_share_s1(df):
    cols = ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]
    values = [_safe_numeric_column(df, c) for c in cols]
    if any(v is None for v in values):
        return _nan_series(df.index)
    paid, moves = values
    return _safe_divide(paid, moves)


def _injury_days_fraction_mean_observed(df):
    slot_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    slots = [_safe_numeric_column(df, c) for c in slot_cols]
    available = [s for s in slots if s is not None]
    if not available:
        return _nan_series(df.index)
    slot_frame = pd.concat(available, axis=1)
    # mean with skipna=True ignores missing slots; all-NaN rows stay NaN.
    return slot_frame.mean(axis=1, skipna=True) / 365.0


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["prevented_goals_to_xg_ratio_s1"] = _prevented_goals_to_xg_ratio_s1(df)
    out["shot_stopping_efficiency_xg_s1"] = _shot_stopping_efficiency_xg_s1(df)
    out["exits_share_of_defensive_workload_s1"] = _exits_share_of_defensive_workload_s1(df)
    out["vertical_pass_share_s1"] = _vertical_pass_share_s1(df)
    out["won_aerial_duels_per_90_s1"] = _won_aerial_duels_per_90_s1(df)
    out["paid_move_share_s1"] = _paid_move_share_s1(df)
    out["injury_days_fraction_mean_observed"] = _injury_days_fraction_mean_observed(df)
    return out