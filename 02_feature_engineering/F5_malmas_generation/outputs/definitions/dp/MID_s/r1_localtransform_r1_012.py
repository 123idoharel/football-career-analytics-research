def _num(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _tier(df):
    if "tier" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=object)
    return df["tier"]


def _rank_within_tier(values, tiers):
    valid = values.notna() & tiers.notna()
    out = pd.Series(np.nan, index=values.index, dtype=float)
    if valid.any():
        out.loc[valid] = values[valid].groupby(tiers[valid]).rank(pct=True)
    return out


def _safe_ratio(numer, denom):
    return (numer / denom).where(denom > 0)


def derive_midfielder_features(df):
    out = pd.DataFrame(index=df.index)
    tiers = _tier(df)

    pp = _num(df, "Progressive passes per 90")
    out["progressive_passes_pct_within_tier"] = _rank_within_tier(pp, tiers)

    acc = _num(df, "Accurate progressive passes, %")
    out["effective_progressive_passes_per_90"] = pp * (acc / 100.0)

    long_p = _num(df, "Long passes per 90")
    passes = _num(df, "Passes per 90")
    out["long_pass_share_of_passing"] = _safe_ratio(long_p, passes)

    interc = _num(df, "Interceptions per 90")
    sda = _num(df, "Successful defensive actions per 90")
    out["interception_share_of_defensive_actions"] = _safe_ratio(interc, sda)

    assists = _num(df, "Assists per 90")
    xa = _num(df, "xA per 90")
    out["assist_overperformance_per_90"] = assists - xa

    dd = _num(df, "Defensive duels per 90")
    ddw = _num(df, "Defensive duels won, %")
    out["effective_defensive_wins_per_90"] = dd * (ddw / 100.0)

    fs = _num(df, "Fouls suffered per 90")
    fo = _num(df, "Fouls per 90")
    out["fouls_suffered_share_of_fouls"] = _safe_ratio(fs, fs + fo)

    mv = _num(df, "mv_season_start_eur")
    log_mv = pd.Series(np.log1p(mv.where(mv > -1).to_numpy()), index=df.index)
    out["log_market_value_pct_within_tier"] = _rank_within_tier(log_mv, tiers)

    sp = _num(df, "Smart passes per 90")
    out["smart_passes_pct_within_tier"] = _rank_within_tier(sp, tiers)

    return out