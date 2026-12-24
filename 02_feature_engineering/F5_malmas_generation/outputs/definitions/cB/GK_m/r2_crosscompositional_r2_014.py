def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _log_positive(s):
    return np.log(s.where(s > 0))


def _safe_ratio(num, den):
    den_ok = den.where(den > 0)
    return num / den_ok


def _tier_centered_log_mv(df, value_series, tier):
    tier_ok = tier.notna()
    vals = value_series.where(tier_ok)
    group_mean = vals.groupby(tier).transform("mean")
    return value_series - group_mean


def _pooled_save_rate(df):
    save_pat = {}
    shots_pat = {}
    for c in df.columns:
        s = str(c)
        if s.startswith("Save rate, %_s"):
            k = s[len("Save rate, %_s"):]
            if k.isdigit():
                save_pat[int(k)] = c
        if s.startswith("Shots against per 90_s"):
            k = s[len("Shots against per 90_s"):]
            if k.isdigit():
                shots_pat[int(k)] = c
    slots = sorted(set(save_pat) & set(shots_pat)) or [1]

    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    cnt = pd.Series(0, index=df.index)

    for k in slots:
        save_col = save_pat.get(k, f"Save rate, %_s{k}")
        shots_col = shots_pat.get(k, f"Shots against per 90_s{k}")
        save = _get_numeric(df, save_col)
        shots = _get_numeric(df, shots_col)
        both = save.notna() & shots.notna()
        num = num + (save * shots).where(both, 0.0)
        den = den + shots.where(both, 0.0)
        cnt = cnt + both.astype(int)

    result = (num / den.where(den > 0)) / 100.0
    result = result.where((den > 0) & (cnt > 0))
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    mv_start = _get_numeric(df, "mv_start_eur_s1")
    mv_end = _get_numeric(df, "mv_end_eur_s1")
    tier = _get_numeric(df, "tier_s1")
    club_tier = _get_numeric(df, "club_tier_s1")

    # 1. Log market value relative to tier peers
    log_mv_start = _log_positive(mv_start)
    out["gk_log_mv_relative_to_tier_peers_s1"] = _tier_centered_log_mv(
        df, log_mv_start, tier
    ).where(log_mv_start.notna() & tier.notna())

    # 2. Shot danger per shot faced
    xg_against = _get_numeric(df, "xG against per 90_s1")
    shots_against = _get_numeric(df, "Shots against per 90_s1")
    out["gk_shot_danger_per_shot_faced_s1"] = _safe_ratio(xg_against, shots_against)

    # 3. Pooled save rate weighted by shots faced
    out["gk_pooled_save_rate_weighted_by_shots_faced_obs"] = _pooled_save_rate(df)

    # 4. In-season market value revaluation (log change)
    log_mv_end = _log_positive(mv_end)
    out["gk_market_value_in_season_revaluation_s1"] = log_mv_end - log_mv_start

    # 5. Vertical pass share of passes
    vertical = _get_numeric(df, "Vertical passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    out["gk_vertical_pass_share_of_passes_s1"] = _safe_ratio(vertical, passes)

    # 6. Competitive standing index
    out["gk_competitive_standing_index_s1"] = 4.0 * (tier - 1.0) + club_tier

    # 7. Prevented goals mean minus tier mean
    if "gk_prevented_goals_mean_observed" in df.columns:
        pg = _get_numeric(df, "gk_prevented_goals_mean_observed")
        pg_mean = pg.where(tier.notna()).groupby(tier).transform("mean")
        out["gk_prevented_goals_mean_minus_tier_mean_obs"] = (pg - pg_mean).where(
            pg.notna()
        )
    else:
        out["gk_prevented_goals_mean_minus_tier_mean_obs"] = np.nan

    return out