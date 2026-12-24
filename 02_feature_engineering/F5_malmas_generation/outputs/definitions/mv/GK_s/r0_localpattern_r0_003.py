def _get_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numer, denom, positive_denom_only=True):
    if positive_denom_only:
        denom = denom.where(denom > 0)
    else:
        denom = denom.where(denom != 0)
    return numer / denom


def _find_tier_column(df):
    for candidate in ["tier", "league_tier", "Tier", "League tier"]:
        if candidate in df.columns:
            return candidate
    return None


def _derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_season_log_change
    if all(c in df.columns for c in ["mv_season_start_eur", "mv_season_end_eur"]):
        start = _get_numeric(df, "mv_season_start_eur")
        end = _get_numeric(df, "mv_season_end_eur")
        start_pos = start.where(start > 0)
        end_pos = end.where(end > 0)
        out["mv_season_log_change"] = np.log(end_pos) - np.log(start_pos)
    else:
        out["mv_season_log_change"] = np.nan

    # 2. save_rate_tier_zscore
    tier_col = _find_tier_column(df)
    if "Save rate, %" in df.columns and tier_col is not None:
        save = _get_numeric(df, "Save rate, %")
        tier = df[tier_col]
        grp = save.groupby(tier)
        tier_mean = grp.transform("mean")
        tier_std = grp.transform("std")
        tier_std = tier_std.where(np.isfinite(tier_std) & (tier_std != 0))
        z = (save - tier_mean) / tier_std
        out["save_rate_tier_zscore"] = z.where(np.isfinite(z))
    else:
        out["save_rate_tier_zscore"] = np.nan

    # 3. exits_per_shot_faced
    if all(c in df.columns for c in ["Exits per 90", "Shots against per 90"]):
        exits = _get_numeric(df, "Exits per 90")
        shots = _get_numeric(df, "Shots against per 90")
        out["exits_per_shot_faced"] = _safe_ratio(exits, shots)
    else:
        out["exits_per_shot_faced"] = np.nan

    # 4. long_ball_share
    if all(c in df.columns for c in ["Long passes per 90", "Passes per 90"]):
        long_p = _get_numeric(df, "Long passes per 90")
        passes = _get_numeric(df, "Passes per 90")
        out["long_ball_share"] = _safe_ratio(long_p, passes)
    else:
        out["long_ball_share"] = np.nan

    # 5. minutes_per_appearance
    if all(c in df.columns for c in ["minutes", "matches"]):
        minutes = _get_numeric(df, "minutes")
        matches = _get_numeric(df, "matches")
        out["minutes_per_appearance"] = _safe_ratio(minutes, matches)
    else:
        out["minutes_per_appearance"] = np.nan

    # 6. long_injury_flag (missing stays NaN)
    if "inj_max_days" in df.columns:
        inj = _get_numeric(df, "inj_max_days")
        flag = (inj >= 60).astype("float")
        out["long_injury_flag"] = flag.where(inj.notna())
    else:
        out["long_injury_flag"] = np.nan

    # 7. prevention_per_expected_goal
    if all(c in df.columns for c in ["Prevented goals per 90", "xG against per 90"]):
        prev = _get_numeric(df, "Prevented goals per 90")
        xg = _get_numeric(df, "xG against per 90")
        out["prevention_per_expected_goal"] = _safe_ratio(prev, xg)
    else:
        out["prevention_per_expected_goal"] = np.nan

    # 8. height_placeholder_flag (missing stays NaN)
    if "height" in df.columns:
        h = _get_numeric(df, "height")
        flag = (h == 0).astype("float")
        out["height_placeholder_flag"] = flag.where(h.notna())
    else:
        out["height_placeholder_flag"] = np.nan

    return out


def derive_features(df):
    return _derive_features(df)