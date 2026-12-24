def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _group_pct_rank(df, group_col, value_col):
    key = df[group_col]
    vals = _numeric(df, value_col)
    tmp = pd.DataFrame({"_key": key, "_val": vals}, index=df.index)
    return tmp.groupby("_key")["_val"].rank(pct=True, na_option="keep")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. shot_assists_pctrank_within_position_score
    base = ["competitive_position_score", "Shot assists per 90"]
    if _has_columns(df, base):
        out["shot_assists_pctrank_within_position_score"] = _group_pct_rank(
            df, "competitive_position_score", "Shot assists per 90"
        )
    else:
        out["shot_assists_pctrank_within_position_score"] = np.nan

    # 2. dribble_success_pctrank_within_tier
    base = ["tier", "Successful dribbles, %"]
    if _has_columns(df, base):
        out["dribble_success_pctrank_within_tier"] = _group_pct_rank(
            df, "tier", "Successful dribbles, %"
        )
    else:
        out["dribble_success_pctrank_within_tier"] = np.nan

    # 3. age_minus_tier_median_age
    base = ["tier", "age"]
    if _has_columns(df, base):
        age = _numeric(df, "age")
        tier_median = age.groupby(df["tier"]).transform("median")
        out["age_minus_tier_median_age"] = age - tier_median
    else:
        out["age_minus_tier_median_age"] = np.nan

    # 4. injury_days_pctrank_within_tier
    base = ["tier", "inj_days_out"]
    if _has_columns(df, base):
        out["injury_days_pctrank_within_tier"] = _group_pct_rank(
            df, "tier", "inj_days_out"
        )
    else:
        out["injury_days_pctrank_within_tier"] = np.nan

    # 5. box_touches_ratio_to_tier_mean
    base = ["tier", "Touches in box per 90"]
    if _has_columns(df, base):
        touches = _numeric(df, "Touches in box per 90")
        tier_mean = touches.groupby(df["tier"]).transform("mean")
        tier_mean = tier_mean.where(tier_mean > 0)
        out["box_touches_ratio_to_tier_mean"] = touches / tier_mean
    else:
        out["box_touches_ratio_to_tier_mean"] = np.nan

    # 6. fouls_suffered_pctrank_within_tier
    base = ["tier", "Fouls suffered per 90"]
    if _has_columns(df, base):
        out["fouls_suffered_pctrank_within_tier"] = _group_pct_rank(
            df, "tier", "Fouls suffered per 90"
        )
    else:
        out["fouls_suffered_pctrank_within_tier"] = np.nan

    # 7. aerial_win_pctrank_within_tier
    base = ["tier", "Aerial duels won, %"]
    if _has_columns(df, base):
        out["aerial_win_pctrank_within_tier"] = _group_pct_rank(
            df, "tier", "Aerial duels won, %"
        )
    else:
        out["aerial_win_pctrank_within_tier"] = np.nan

    return out