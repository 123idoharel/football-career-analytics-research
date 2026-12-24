def _safe_numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _regime_shift_count(values):
    observed = [float(v) for v in values if not pd.isna(v)]
    if len(observed) < 3:
        return np.nan
    diffs = np.diff(np.asarray(observed, dtype=float))
    signs = np.sign(diffs)
    signs = signs[signs != 0]
    if len(signs) < 2:
        return 0.0
    return float(np.sum(signs[1:] != signs[:-1]))


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # sweeping_per_shot_faced_s1
    exits_90_s1 = _safe_numeric_column(df, "Exits per 90_s1")
    shots_against_90_s1 = _safe_numeric_column(df, "Shots against per 90_s1")
    out["sweeping_per_shot_faced_s1"] = _safe_ratio(exits_90_s1, shots_against_90_s1)

    # aerial_wins_per_90_s1
    aerial_duels_90_s1 = _safe_numeric_column(df, "Aerial duels per 90_s1")
    aerial_won_pct_s1 = _safe_numeric_column(df, "Aerial duels won, %_s1")
    out["aerial_wins_per_90_s1"] = aerial_duels_90_s1 * aerial_won_pct_s1 / 100.0

    # vertical_pass_share_s1
    vertical_passes_90_s1 = _safe_numeric_column(df, "Vertical passes per 90_s1")
    passes_90_s1 = _safe_numeric_column(df, "Passes per 90_s1")
    out["vertical_pass_share_s1"] = _safe_ratio(vertical_passes_90_s1, passes_90_s1)

    # save_rate_regime_shifts
    save_rate_cols = [
        "Save rate, %_s1",
        "Save rate, %_s2",
        "Save rate, %_s3",
        "Save rate, %_s4",
        "Save rate, %_s5",
    ]
    save_rate_frame = pd.DataFrame(
        {c: _safe_numeric_column(df, c) for c in save_rate_cols},
        index=df.index,
    )
    out["save_rate_regime_shifts"] = pd.Series(
        [_regime_shift_count(row) for row in save_rate_frame.itertuples(index=False, name=None)],
        index=df.index,
        dtype=float,
    )

    # save_rate_low_tail_flag_s1
    save_rate_s1 = _safe_numeric_column(df, "Save rate, %_s1")
    low_tail = (save_rate_s1 < 57.64).astype(float)
    low_tail = low_tail.where(save_rate_s1.notna())
    out["save_rate_low_tail_flag_s1"] = low_tail

    # club_tier_step_at_move
    club_tier_d = _safe_numeric_column(df, "club_tier_d")
    club_tier_s1 = _safe_numeric_column(df, "club_tier_s1")
    out["club_tier_step_at_move"] = club_tier_d - club_tier_s1

    # xg_faced_per_shot_s1
    xg_against_90_s1 = _safe_numeric_column(df, "xG against per 90_s1")
    out["xg_faced_per_shot_s1"] = _safe_ratio(xg_against_90_s1, shots_against_90_s1)

    return out[
        [
            "sweeping_per_shot_faced_s1",
            "aerial_wins_per_90_s1",
            "vertical_pass_share_s1",
            "save_rate_regime_shifts",
            "save_rate_low_tail_flag_s1",
            "club_tier_step_at_move",
            "xg_faced_per_shot_s1",
        ]
    ]