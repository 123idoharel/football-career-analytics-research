def _norm(name):
    return str(name).strip().lower()


def _find_column(df, exact=None, tokens=None, suffix=None, exclude=None):
    cols = list(df.columns)
    if exact:
        for c in cols:
            if _norm(c) == exact.lower():
                return c
    if tokens:
        for c in cols:
            n = _norm(c)
            if all(t.lower() in n for t in tokens):
                if exclude and any(e.lower() in n for e in exclude):
                    continue
                if suffix and not n.endswith(suffix.lower()):
                    continue
                return c
    return None


def _numeric_series(df, exact=None, tokens=None, suffix=None, exclude=None):
    col = _find_column(df, exact=exact, tokens=tokens, suffix=suffix, exclude=exclude)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _save_rate_matrix(df):
    series = []
    for k in range(1, 6):
        series.append(
            _numeric_series(
                df,
                exact=f"save rate, %_s{k}",
                tokens=["save", "rate"],
                suffix=f"_s{k}",
            )
        )
    return pd.concat(series, axis=1)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # club_level_step_up
    club_tier_d = _numeric_series(df, exact="club_tier_d", tokens=["club", "tier"], suffix="_d")
    club_tier_s1 = _numeric_series(df, exact="club_tier_s1", tokens=["club", "tier"], suffix="_s1")
    out["club_level_step_up"] = club_tier_s1 - club_tier_d

    # prevented_goals_per_xg_faced_s1
    prevented = _numeric_series(df, tokens=["prevented", "goals"], suffix="_s1")
    xg_against = _numeric_series(df, tokens=["xg", "against"], suffix="_s1")
    out["prevented_goals_per_xg_faced_s1"] = _safe_divide(prevented, xg_against)

    # league_tier_step_up
    tier_d = _numeric_series(df, exact="tier_d", tokens=["tier"], suffix="_d", exclude=["club"])
    tier_s1 = _numeric_series(df, exact="tier_s1", tokens=["tier"], suffix="_s1", exclude=["club"])
    out["league_tier_step_up"] = tier_s1 - tier_d

    # market_value_to_peak_fee_ratio
    mv = _numeric_series(df, exact="mv_pre_transfer_eur", tokens=["mv", "pre", "transfer"])
    if mv.isna().all():
        mv = _numeric_series(df, tokens=["market", "value"])
    peak_fee = _numeric_series(df, exact="tm_prior_max_fee_eur_s1", tokens=["max", "fee"], suffix="_s1")
    out["market_value_to_peak_fee_ratio"] = _safe_divide(mv, peak_fee)

    # save rate features
    save_all = _save_rate_matrix(df)
    save_s1 = save_all.iloc[:, 0]
    older = save_all.iloc[:, 1:]
    older_mean = older.mean(axis=1, skipna=True)
    older_count = older.notna().sum(axis=1)
    contrast = save_s1 - older_mean
    valid_contrast = save_s1.notna() & (older_count > 0)
    out["save_rate_recent_vs_history_contrast"] = contrast.where(valid_contrast)

    observed_count = save_all.notna().sum(axis=1)
    mean_all = save_all.mean(axis=1, skipna=True)
    sd_all = save_all.std(axis=1, skipna=True, ddof=0)
    positive_mean = mean_all.where(mean_all > 0)
    cv = sd_all / positive_mean
    out["save_rate_consistency_cv"] = cv.where(observed_count >= 2)

    # minutes_per_appearance_s1
    minutes = _numeric_series(df, exact="minutes_s1", tokens=["minutes"], suffix="_s1")
    matches = _numeric_series(df, exact="matches_s1", tokens=["matches"], suffix="_s1")
    out["minutes_per_appearance_s1"] = _safe_divide(minutes, matches)

    # build_up_accuracy_gap_s1
    short_acc = _numeric_series(
        df, exact="accurate short / medium passes, %_s1", tokens=["accurate", "short"], suffix="_s1"
    )
    long_acc = _numeric_series(
        df, exact="accurate long passes, %_s1", tokens=["accurate", "long"], suffix="_s1"
    )
    out["build_up_accuracy_gap_s1"] = short_acc - long_acc

    return out