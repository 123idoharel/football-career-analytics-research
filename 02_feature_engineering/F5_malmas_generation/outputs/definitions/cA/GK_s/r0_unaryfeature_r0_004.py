def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _log10_mv_start_eur(df):
    mv = _numeric_column(df, "mv_start_eur")
    valid = mv > 0
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out[valid] = np.log10(mv[valid])
    return out.rename("log10_mv_start_eur")


def _is_top_quartile_club(df):
    tier = _numeric_column(df, "club_tier")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out[tier == 1] = 1.0
    out[tier.isin([2, 3, 4])] = 0.0
    return out.rename("is_top_quartile_club")


def _workload_band(df):
    minutes = _numeric_column(df, "minutes")
    conds = [
        minutes < 900,
        (minutes >= 900) & (minutes < 2700),
        minutes >= 2700,
    ]
    out = np.select(conds, [0.0, 1.0, 2.0], default=np.nan)
    return pd.Series(out, index=df.index, dtype=float, name="workload_band")


def _injury_severity_band(df):
    days = _numeric_column(df, "inj_max_days")
    conds = [
        days == 0,
        (days >= 1) & (days <= 14),
        (days >= 15) & (days <= 42),
        days > 42,
    ]
    out = np.select(conds, [0.0, 1.0, 2.0, 3.0], default=np.nan)
    return pd.Series(out, index=df.index, dtype=float, name="injury_severity_band")


def _age_development_stage(df):
    age = _numeric_column(df, "age")
    conds = [
        age <= 21,
        (age >= 22) & (age <= 25),
        (age >= 26) & (age <= 29),
        age >= 30,
    ]
    out = np.select(conds, [0.0, 1.0, 2.0, 3.0], default=np.nan)
    return pd.Series(out, index=df.index, dtype=float, name="age_development_stage")


def _outperforms_xg_flag(df):
    ppg = _numeric_column(df, "Prevented goals per 90")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out[ppg > 0] = 1.0
    out[ppg <= 0] = 0.0
    return out.rename("outperforms_xg_flag")


def _top_quartile_save_rate_flag(df):
    sr = _numeric_column(df, "Save rate, %")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = sr.notna()
    out[valid] = (sr[valid] >= 74.48).astype(float)
    return out.rename("top_quartile_save_rate_flag")


def _recurrent_injury_flag(df):
    cnt = _numeric_column(df, "inj_count")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out[cnt >= 2] = 1.0
    out[(cnt >= 0) & (cnt < 2)] = 0.0
    return out.rename("recurrent_injury_flag")


def _tall_goalkeeper_flag(df):
    height = _numeric_column(df, "height")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = height.notna()
    out[valid] = (height[valid] >= 190).astype(float)
    return out.rename("tall_goalkeeper_flag")


def build_derived_features(df):
    parts = [
        _log10_mv_start_eur(df),
        _is_top_quartile_club(df),
        _workload_band(df),
        _injury_severity_band(df),
        _age_development_stage(df),
        _outperforms_xg_flag(df),
        _top_quartile_save_rate_flag(df),
        _recurrent_injury_flag(df),
        _tall_goalkeeper_flag(df),
    ]
    return pd.concat(parts, axis=1).reindex(df.index)