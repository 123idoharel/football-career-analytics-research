def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _label_series(s):
    num = pd.to_numeric(s, errors="coerce")
    is_num = num.notna()
    int_like = is_num & (num % 1 == 0)
    labels = pd.Series(np.nan, index=s.index, dtype=object)
    if int_like.any():
        labels.loc[int_like] = num.loc[int_like].astype(int).astype(str)
    other = s.notna() & ~int_like
    if other.any():
        labels.loc[other] = s.loc[other].astype(str).str.strip()
    return labels


def _mv_log_growth_season(df):
    start = _get_numeric(df, "mv_start_eur")
    end = _get_numeric(df, "mv_end_eur")
    valid = (start > 0) & (end > 0)
    ratio = end / start.where(valid)
    return np.log(ratio.where(valid))


def _finishing_over_xg_ratio(df):
    goals = _get_numeric(df, "Goals per 90")
    xg = _get_numeric(df, "xG per 90")
    valid = xg > 0
    return (goals - xg) / xg.where(valid)


def _xA_per_key_pass(df):
    xa = _get_numeric(df, "xA per 90")
    kp = _get_numeric(df, "Key passes per 90")
    valid = kp > 0
    return xa / kp.where(valid)


def _minutes_share_of_appearances(df):
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    valid = matches > 0
    return minutes / (matches.where(valid) * 90)


def _injury_single_spell_concentration(df):
    max_days = _get_numeric(df, "inj_max_days")
    days_out = _get_numeric(df, "inj_days_out")
    valid = days_out > 0
    return max_days / days_out.where(valid)


def _progressive_pass_share(df):
    prog = _get_numeric(df, "Progressive passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    valid = passes > 0
    return prog / passes.where(valid)


def _age_career_phase(df):
    age = _get_numeric(df, "age")
    phase = pd.Series(np.nan, index=df.index, dtype=object)
    phase.loc[age < 23] = "pre_peak"
    phase.loc[(age >= 23) & (age <= 28)] = "peak"
    phase.loc[age > 28] = "post_peak"
    return phase


def _competition_context_cell(df):
    if "tier" in df.columns:
        tier_lab = _label_series(df["tier"])
    else:
        tier_lab = pd.Series(np.nan, index=df.index, dtype=object)
    if "club_tier" in df.columns:
        club_lab = _label_series(df["club_tier"])
    else:
        club_lab = pd.Series(np.nan, index=df.index, dtype=object)
    cell = pd.Series(np.nan, index=df.index, dtype=object)
    valid = tier_lab.notna() & club_lab.notna()
    if valid.any():
        cell.loc[valid] = (
            tier_lab.loc[valid].astype(str) + "_" + club_lab.loc[valid].astype(str)
        )
    return cell


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["mv_log_growth_season"] = _mv_log_growth_season(df).astype(float)
    out["finishing_over_xg_ratio"] = _finishing_over_xg_ratio(df).astype(float)
    out["xA_per_key_pass"] = _xA_per_key_pass(df).astype(float)
    out["minutes_share_of_appearances"] = _minutes_share_of_appearances(df).astype(float)
    out["injury_single_spell_concentration"] = _injury_single_spell_concentration(df).astype(float)
    out["progressive_pass_share"] = _progressive_pass_share(df).astype(float)
    out["age_career_phase"] = _age_career_phase(df)
    out["competition_context_cell"] = _competition_context_cell(df)
    return out