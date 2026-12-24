def _get_numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _required_columns_present(df, columns):
    return [c for c in columns if c not in df.columns]


def _safe_divide(numerator, denominator, positive_only=False):
    if positive_only:
        valid = denominator > 0
    else:
        valid = denominator.notna() & (denominator != 0)
    return numerator / denominator.where(valid)


def compute_derived_features(df):
    base_columns = [
        "Conceded goals per 90_s1", "Conceded goals per 90_s2",
        "Conceded goals per 90_s3", "Conceded goals per 90_s4",
        "Conceded goals per 90_s5",
        "xG against per 90_s1", "xG against per 90_s2",
        "xG against per 90_s3", "xG against per 90_s4",
        "xG against per 90_s5",
    ]
    _required_columns_present(df, base_columns)

    slots = [1, 2, 3, 4, 5]
    out = pd.DataFrame(index=df.index)

    # 1. Defensive finishing gap (career mean)
    gaps = pd.concat(
        [
            _get_numeric_column(df, f"Conceded goals per 90_s{k}")
            - _get_numeric_column(df, f"xG against per 90_s{k}")
            for k in slots
        ],
        axis=1,
    )
    out["defensive_finishing_gap_career_mean"] = gaps.mean(axis=1, skipna=True)

    # 2. Sweeping intensity per shot faced
    sweep_ratios = []
    for k in slots:
        shots = _get_numeric_column(df, f"Shots against per 90_s{k}")
        exits = _get_numeric_column(df, f"Exits per 90_s{k}")
        sweep_ratios.append(_safe_divide(exits, shots, positive_only=True))
    out["sweeping_intensity_per_shot_faced"] = pd.concat(
        sweep_ratios, axis=1
    ).mean(axis=1, skipna=True)

    # 3. Long ball distance share (career)
    weighted = []
    for k in slots:
        passes = _get_numeric_column(df, f"Passes per 90_s{k}")
        long_passes = _get_numeric_column(df, f"Long passes per 90_s{k}")
        avg_len = _get_numeric_column(df, f"Average long pass length, m_s{k}")
        share = _safe_divide(long_passes, passes, positive_only=True)
        weighted.append(share * avg_len)
    out["long_ball_distance_share_career"] = pd.concat(
        weighted, axis=1
    ).mean(axis=1, skipna=True)

    # 4. Save rate volatility over seasons (coefficient of variation)
    save_rates = pd.concat(
        [_get_numeric_column(df, f"Save rate, %_s{k}") for k in slots],
        axis=1,
    )
    sr_mean = save_rates.mean(axis=1, skipna=True)
    sr_std = save_rates.std(axis=1, ddof=0, skipna=True)
    sr_count = save_rates.notna().sum(axis=1)
    cv = sr_std / sr_mean.where(sr_mean.notna() & (sr_mean != 0))
    out["save_rate_volatility_over_seasons"] = cv.where(sr_count >= 2)

    # 5. Tier trajectory net moves
    tier_s1 = _get_numeric_column(df, "tier_s1")
    moves = pd.concat(
        [tier_s1 - _get_numeric_column(df, f"tier_s{k}") for k in [2, 3, 4, 5]],
        axis=1,
    )
    out["tier_trajectory_net_moves"] = moves.mean(axis=1, skipna=True).where(
        tier_s1.notna()
    )

    # 6. Club standing change s1 -> s2
    club_s1 = _get_numeric_column(df, "club_tier_s1")
    club_s2 = _get_numeric_column(df, "club_tier_s2")
    out["club_standing_change_s1_s2"] = club_s2 - club_s1

    # 7. Injury days per 90 minutes (season 1)
    inj_days = _get_numeric_column(df, "inj_days_out_s1")
    minutes = _get_numeric_column(df, "minutes_s1")
    minutes_90 = minutes / 90
    out["injury_days_per_90_minutes_s1"] = inj_days / minutes_90.where(
        minutes.notna() & (minutes > 0)
    )

    # 8. Valuation momentum vs clean sheet change
    mv1 = _get_numeric_column(df, "mv_start_eur_s1")
    mv2 = _get_numeric_column(df, "mv_start_eur_s2")
    valid_mv = (mv1 > 0) & (mv2 > 0)
    val_growth = np.log(mv1.where(valid_mv) / mv2.where(valid_mv))
    cs1 = _get_numeric_column(df, "clean_sheet_rate_s1")
    cs2 = _get_numeric_column(df, "clean_sheet_rate_s2")
    cs_change = cs1 - cs2
    out["valuation_momentum_vs_clean_sheet_change"] = val_growth * np.sign(cs_change)

    # 9. Tier-weighted prevented goals (season 1)
    prevented_s1 = _get_numeric_column(df, "Prevented goals per 90_s1")
    out["tier_weighted_prevented_goals_s1"] = prevented_s1 * (9 - tier_s1) / 8

    feature_names = [
        "defensive_finishing_gap_career_mean",
        "sweeping_intensity_per_shot_faced",
        "long_ball_distance_share_career",
        "save_rate_volatility_over_seasons",
        "tier_trajectory_net_moves",
        "club_standing_change_s1_s2",
        "injury_days_per_90_minutes_s1",
        "valuation_momentum_vs_clean_sheet_change",
        "tier_weighted_prevented_goals_s1",
    ]
    return out[feature_names].astype("float64")