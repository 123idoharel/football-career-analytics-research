def _num_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _age_tier_valuation_residual(df):
    cols = ["mv_season_end_eur", "age", "tier"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    mv = _num_col(df, "mv_season_end_eur")
    age = _num_col(df, "age")
    tier = df["tier"]

    valid = mv.notna() & age.notna() & tier.notna()
    lv = _nan_series(df)
    pos = valid & (mv > 0)
    lv.loc[pos] = np.log(mv.loc[pos])

    use = lv.notna()
    if not use.any():
        return result

    g = pd.DataFrame({
        "lv": lv[use],
        "tier": tier[use],
        "band": np.floor(age[use] / 3.0),
    })
    grp = g.groupby(["tier", "band"])["lv"]
    cnt = grp.transform("count")
    mean = grp.transform("mean")
    resid = (g["lv"] - mean).where(cnt >= 5)
    result.loc[resid.index] = resid
    return result


def _shot_quality_adjusted_save_gap(df):
    cols = ["Save rate, %", "xG against per 90", "Shots against per 90"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    save = _num_col(df, "Save rate, %")
    xg = _num_col(df, "xG against per 90")
    shots = _num_col(df, "Shots against per 90")

    shots_safe = shots.where(shots > 0)
    expected = 100.0 * (1.0 - xg / shots_safe)
    result = save - expected
    return result.astype(float)


def _injury_adjusted_availability_minutes(df):
    cols = ["minutes", "inj_days_out"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    minutes = _num_col(df, "minutes")
    inj = _num_col(df, "inj_days_out")
    availability = (1.0 - inj / 365.0).clip(lower=0.0, upper=1.0)
    result = minutes * availability
    result = result.where(minutes.notna() & inj.notna())
    return result.astype(float)


def _failed_long_passes_per_90(df):
    cols = ["Long passes per 90", "Accurate long passes, %"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    lp = _num_col(df, "Long passes per 90")
    acc = _num_col(df, "Accurate long passes, %")
    result = lp * (100.0 - acc) / 100.0
    result = result.where(lp.notna() & acc.notna())
    return result.astype(float)


def _height_relative_to_tier_median(df):
    cols = ["height", "tier"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    raw = _num_col(df, "height")
    tier = df["tier"]
    h = raw.where(raw > 0)

    use = h.notna() & tier.notna()
    if not use.any():
        return result

    g = pd.DataFrame({"h": h[use], "tier": tier[use]})
    grp = g.groupby("tier")["h"]
    med = grp.transform("median")
    sd = grp.transform("std")
    resid = (g["h"] - med).where(sd > 0)
    result.loc[resid.index] = resid
    return result


def _keeper_share_of_defensive_actions(df):
    cols = ["Exits per 90", "Successful defensive actions per 90"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    exits = _num_col(df, "Exits per 90")
    succ = _num_col(df, "Successful defensive actions per 90")
    total = exits + succ
    total_safe = total.where(total > 0)
    result = exits / total_safe
    return result.astype(float)


def _ball_involvement_per_shot_faced(df):
    cols = ["Passes per 90", "Shots against per 90"]
    result = _nan_series(df)
    if not _all_present(df, cols):
        return result

    passes = _num_col(df, "Passes per 90")
    shots = _num_col(df, "Shots against per 90")
    shots_safe = shots.where(shots > 0)
    result = passes / shots_safe
    return result.astype(float)


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)
    out["age_tier_valuation_residual"] = _age_tier_valuation_residual(df)
    out["shot_quality_adjusted_save_gap"] = _shot_quality_adjusted_save_gap(df)
    out["injury_adjusted_availability_minutes"] = _injury_adjusted_availability_minutes(df)
    out["failed_long_passes_per_90"] = _failed_long_passes_per_90(df)
    out["height_relative_to_tier_median"] = _height_relative_to_tier_median(df)
    out["keeper_share_of_defensive_actions"] = _keeper_share_of_defensive_actions(df)
    out["ball_involvement_per_shot_faced"] = _ball_involvement_per_shot_faced(df)
    return out