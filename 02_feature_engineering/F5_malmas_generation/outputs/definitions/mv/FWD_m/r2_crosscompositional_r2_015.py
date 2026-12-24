def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: {col}")
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numer, denom):
    denom = denom.where(denom != 0)
    return numer / denom


def derive_features(df):
    required = [
        "Touches in box per 90_s1",
        "tier_s1",
        "minutes_s1",
        "inj_days_out_s1",
        "Aerial duels per 90_s1",
        "Aerial duels won, %_s1",
        "xA per 90_s1",
        "xG per 90_s1",
        "Offensive duels per 90_s1",
        "Duels per 90_s1",
        "tm_prior_move_count_s1",
        "age_s1",
        "Defensive duels per 90_s1",
        "Defensive duels won, %_s1",
        "mv_season_end_eur_s1",
        "Head goals per 90_s1",
        "Goals per 90_s1",
    ]
    for col in required:
        if col not in df.columns:
            raise KeyError(f"Required base column missing: {col}")

    out = pd.DataFrame(index=df.index)

    touches_box = _safe_col(df, "Touches in box per 90_s1")
    tier = _safe_col(df, "tier_s1")
    minutes = _safe_col(df, "minutes_s1")
    inj_days = _safe_col(df, "inj_days_out_s1")
    aerial_per90 = _safe_col(df, "Aerial duels per 90_s1")
    aerial_pct = _safe_col(df, "Aerial duels won, %_s1")
    xa = _safe_col(df, "xA per 90_s1")
    xg = _safe_col(df, "xG per 90_s1")
    off_duels = _safe_col(df, "Offensive duels per 90_s1")
    duels = _safe_col(df, "Duels per 90_s1")
    moves = _safe_col(df, "tm_prior_move_count_s1")
    age = _safe_col(df, "age_s1")
    def_duels = _safe_col(df, "Defensive duels per 90_s1")
    def_pct = _safe_col(df, "Defensive duels won, %_s1")
    mv = _safe_col(df, "mv_season_end_eur_s1")
    head_goals = _safe_col(df, "Head goals per 90_s1")
    goals = _safe_col(df, "Goals per 90_s1")

    # 1. Tier-adjusted box touches
    out["box_presence_tier_adjusted_s1"] = touches_box * (9 - tier) / 8

    # 2. Minutes per available day
    available_days = 365 - inj_days
    out["minutes_per_available_day_s1"] = _safe_divide(
        minutes, available_days.where(available_days > 0)
    )

    # 3. Aerial duels won per 90
    out["aerial_duels_won_per90_s1"] = aerial_per90 * aerial_pct / 100

    # 4. Creation minus finishing balance
    out["creation_minus_finishing_balance_s1"] = xa - xg

    # 5. Attacking duel share
    out["attacking_duel_share_s1"] = _safe_divide(off_duels, duels)

    # 6. Club moves per career year
    out["club_moves_per_career_year_s1"] = _safe_divide(moves, age)

    # 7. Won defensive duels per 90
    out["won_defensive_duels_per90_s1"] = def_duels * def_pct / 100

    # 8. Log market value per 90 minutes
    minutes_90 = minutes / 90
    valid_mv = mv.where(mv > 0)
    valid_min90 = minutes_90.where(minutes > 0)
    ratio = valid_mv / valid_min90
    out["log_market_value_per_90_minutes_s1"] = np.log(ratio.where(ratio > 0))

    # 9. Head goal share
    out["head_goal_share_s1"] = _safe_divide(head_goals, goals)

    # 10. Tier-adjusted xA per 90
    out["tier_adjusted_xa_per90_s1"] = xa * (9 - tier) / 8

    return out