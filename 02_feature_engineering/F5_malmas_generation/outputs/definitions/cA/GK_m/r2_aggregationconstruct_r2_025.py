def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _row_mean(series_list, index):
    if not series_list:
        return pd.Series(np.nan, index=index, dtype="float64")
    stacked = pd.concat(series_list, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _safe_div(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _tier_weighted_prevented(df):
    slots = []
    for k in range(1, 6):
        p = _col(df, f"Prevented goals per 90_s{k}")
        t = _col(df, f"tier_s{k}")
        valid = p.notna() & t.notna()
        slots.append((p * (9 - t) / 8).where(valid))
    return _row_mean(slots, df.index)


def _conceded_cv(df):
    mat = pd.concat(
        [_col(df, f"Conceded goals per 90_s{k}") for k in range(1, 6)], axis=1
    )
    n = mat.notna().sum(axis=1)
    mean = mat.mean(axis=1, skipna=True)
    std = mat.std(axis=1, ddof=0, skipna=True)
    ok = (n >= 2) & (mean > 0)
    return (std / mean.where(ok)).where(ok)


def _injury_spells_per_appearance(df):
    slots = []
    for k in range(1, 6):
        inj = _col(df, f"inj_count_s{k}")
        m = _col(df, f"matches_s{k}")
        valid = inj.notna() & m.notna() & (m > 0)
        slots.append(_safe_div(inj, m).where(valid))
    return _row_mean(slots, df.index)


def _career_moves_per_year_s1(df):
    moves = _col(df, "tm_prior_move_count_s1")
    age = _col(df, "age_s1")
    exposure = age - 16
    valid = moves.notna() & exposure.notna() & (exposure > 0)
    return _safe_div(moves, exposure).where(valid)


def _club_tier_observed_mean(df):
    slots = [_col(df, f"club_tier_s{k}") for k in range(1, 6)]
    return _row_mean(slots, df.index)


def _aerial_duels_won_per90(df):
    slots = []
    for k in range(1, 6):
        d = _col(df, f"Aerial duels per 90_s{k}")
        pct = _col(df, f"Aerial duels won, %_s{k}")
        valid = d.notna() & pct.notna()
        slots.append((d * pct / 100).where(valid))
    return _row_mean(slots, df.index)


def _forward_pass_share(df):
    slots = []
    for k in range(1, 6):
        fwd = _col(df, f"Forward passes per 90_s{k}")
        pas = _col(df, f"Passes per 90_s{k}")
        valid = fwd.notna() & pas.notna() & (pas > 0)
        slots.append(_safe_div(fwd, pas).where(valid))
    return _row_mean(slots, df.index)


def _paid_transfer_share_s1(df):
    paid = _col(df, "tm_prior_paid_transfer_count_s1")
    moves = _col(df, "tm_prior_move_count_s1")
    valid = paid.notna() & moves.notna() & (moves > 0)
    return _safe_div(paid, moves).where(valid)


def _top_tier_season_share(df):
    tiers = pd.concat([_col(df, f"tier_s{k}") for k in range(1, 6)], axis=1)
    observed = tiers.notna().sum(axis=1)
    top = (tiers == 1).sum(axis=1)
    return _safe_div(top.astype("float64"), observed.astype("float64")).where(observed >= 1)


def _accurate_vertical_passes_per90(df):
    slots = []
    for k in range(1, 6):
        v = _col(df, f"Vertical passes per 90_s{k}")
        acc = _col(df, f"Accurate vertical passes, %_s{k}")
        valid = v.notna() & acc.notna()
        slots.append((v * acc / 100).where(valid))
    return _row_mean(slots, df.index)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["tier_weighted_prevented_goals_observed_mean"] = _tier_weighted_prevented(df)
    out["conceded_goals_cv_observed"] = _conceded_cv(df)
    out["injury_spells_per_appearance_observed"] = _injury_spells_per_appearance(df)
    out["career_moves_per_year_s1"] = _career_moves_per_year_s1(df)
    out["club_tier_observed_mean"] = _club_tier_observed_mean(df)
    out["aerial_duels_won_per90_observed_mean"] = _aerial_duels_won_per90(df)
    out["forward_pass_share_observed_mean"] = _forward_pass_share(df)
    out["paid_transfer_share_of_moves_s1"] = _paid_transfer_share_s1(df)
    out["top_tier_season_share_observed"] = _top_tier_season_share(df)
    out["accurate_vertical_passes_per90_observed_mean"] = _accurate_vertical_passes_per90(df)
    return out