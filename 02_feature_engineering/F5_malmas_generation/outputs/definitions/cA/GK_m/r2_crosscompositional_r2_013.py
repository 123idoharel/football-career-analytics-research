def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _valuation_per_xg_against_s1(df):
    mv = _col(df, "mv_end_eur_s1")
    xg = _col(df, "xG against per 90_s1")
    valid = mv.notna() & xg.notna() & (mv > 0) & (xg > 0)
    log_mv = np.log(mv.where(valid))
    result = log_mv / xg.where(valid)
    return result.where(np.isfinite(result))


def _prevention_gain_across_club_move(df):
    t1 = _col(df, "club_tier_s1")
    t2 = _col(df, "club_tier_s2")
    p1 = _col(df, "Prevented goals per 90_s1")
    p2 = _col(df, "Prevented goals per 90_s2")
    diff = t2 - t1
    valid = t1.notna() & t2.notna() & p1.notna() & p2.notna() & diff.notna() & (diff != 0)
    result = (p1 - p2) * np.sign(diff)
    result = result.where(valid)
    return result.where(np.isfinite(result))


def _effective_distribution_reach_s1(df):
    long_p = _col(df, "Long passes per 90_s1")
    avg_len = _col(df, "Average long pass length, m_s1")
    acc = _col(df, "Accurate long passes, %_s1")
    passes = _col(df, "Passes per 90_s1")
    valid = (long_p.notna() & avg_len.notna() & acc.notna() & passes.notna() & (passes > 0))
    result = long_p * avg_len * (acc / 100.0) / passes.where(valid)
    result = result.where(valid)
    return result.where(np.isfinite(result))


def _tier_adjusted_playing_time_growth(df):
    def slot_value(k):
        mins = _col(df, f"minutes_s{k}")
        matches = _col(df, f"matches_s{k}")
        tier = _col(df, f"tier_s{k}")
        valid = mins.notna() & matches.notna() & tier.notna() & (matches > 0)
        m = (mins / matches.where(valid)) * (9.0 - tier) / 8.0
        return m.where(valid), valid

    m1, v1 = slot_value(1)
    m2, v2 = slot_value(2)
    result = (m1 - m2).where(v1 & v2)
    return result.where(np.isfinite(result))


def _injury_burden_per_age_year_observed(df):
    inj1 = _col(df, "inj_days_out_s1")
    inj2 = _col(df, "inj_days_out_s2")
    min1 = _col(df, "minutes_s1")
    min2 = _col(df, "minutes_s2")
    age1 = _col(df, "age_s1")
    age2 = _col(df, "age_s2")

    obs1 = inj1.notna() & min1.notna()
    obs2 = inj2.notna() & min2.notna()
    any_obs = obs1 | obs2

    total_inj = inj1.where(obs1).add(inj2.where(obs2), fill_value=0.0).where(any_obs)
    total_min = min1.where(obs1).add(min2.where(obs2), fill_value=0.0).where(any_obs)

    age_obs1 = age1.where(obs1 & age1.notna())
    age_obs2 = age2.where(obs2 & age2.notna())
    youngest = pd.concat([age_obs1, age_obs2], axis=1).min(axis=1, skipna=True)

    span = age1 - youngest
    valid = (
        total_inj.notna()
        & total_min.notna()
        & (total_min != 0)
        & span.notna()
        & (span != 0)
    )
    result = total_inj / span.where(valid)
    result = result.where(valid)
    return result.where(np.isfinite(result))


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["valuation_per_xg_against_s1"] = _valuation_per_xg_against_s1(df)
    out["prevention_gain_across_club_move"] = _prevention_gain_across_club_move(df)
    out["effective_distribution_reach_s1"] = _effective_distribution_reach_s1(df)
    out["tier_adjusted_playing_time_growth"] = _tier_adjusted_playing_time_growth(df)
    out["injury_burden_per_age_year_observed"] = _injury_burden_per_age_year_observed(df)
    return out