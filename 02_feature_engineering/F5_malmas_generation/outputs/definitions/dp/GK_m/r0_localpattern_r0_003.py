def _safe_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_matrix(df, cols):
    return pd.DataFrame({c: _safe_numeric(df, c) for c in cols}, index=df.index)


def _save_rate_s1_minus_career_mean(df):
    s1 = _safe_numeric(df, 'Save rate, %_s1')
    older_cols = [f'Save rate, %_s{k}' for k in range(2, 6)]
    older = _safe_matrix(df, older_cols)
    obs_mean = older.mean(axis=1, skipna=True)
    return s1 - obs_mean


def _save_rate_s1_z_within_tier(df):
    s1 = _safe_numeric(df, 'Save rate, %_s1')
    if 'tier_s1' in df.columns:
        tier = df['tier_s1']
    else:
        tier = pd.Series(np.nan, index=df.index)
    tmp = pd.DataFrame({'v': s1, 'g': tier}, index=df.index)
    g = tmp.groupby('g')['v']
    grp_mean = g.transform('mean')
    grp_std = g.transform('std').replace(0, np.nan)
    return (s1 - grp_mean) / grp_std


def _prevented_goals_per_xg_faced_s1(df):
    prevented = _safe_numeric(df, 'Prevented goals per 90_s1')
    xg = _safe_numeric(df, 'xG against per 90_s1')
    return prevented / xg.where(xg > 0)


def _injury_affected_seasons_share(df):
    cols = [f'inj_days_out_s{k}' for k in range(1, 6)]
    M = _safe_matrix(df, cols)
    observed = M.notna().sum(axis=1)
    material = (M > 0).sum(axis=1)
    return material / observed.where(observed > 0)


def _save_rate_trend_slope(df):
    cols = [f'Save rate, %_s{k}' for k in range(1, 6)]
    M = _safe_matrix(df, cols).to_numpy(dtype=float)
    ks = np.arange(1, 6)
    t_all = -ks.astype(float)
    slopes = np.full(M.shape[0], np.nan, dtype=float)
    for i in range(M.shape[0]):
        row = M[i]
        mask = ~np.isnan(row)
        if mask.sum() < 2:
            continue
        slopes[i] = np.polyfit(t_all[mask], row[mask], 1)[0]
    return pd.Series(slopes, index=df.index)


def _tier_change_at_move(df):
    tier_d = _safe_numeric(df, 'tier_d')
    tier_s1 = _safe_numeric(df, 'tier_s1')
    return tier_d - tier_s1


def _long_pass_share_s1(df):
    long_p = _safe_numeric(df, 'Long passes per 90_s1')
    passes = _safe_numeric(df, 'Passes per 90_s1')
    return long_p / passes.where(passes > 0)


def _minutes_per_appearance_s1(df):
    minutes = _safe_numeric(df, 'minutes_s1')
    matches = _safe_numeric(df, 'matches_s1')
    return minutes / matches.where(matches > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out['save_rate_s1_minus_career_mean'] = _save_rate_s1_minus_career_mean(df)
    out['save_rate_s1_z_within_tier'] = _save_rate_s1_z_within_tier(df)
    out['prevented_goals_per_xg_faced_s1'] = _prevented_goals_per_xg_faced_s1(df)
    out['injury_affected_seasons_share'] = _injury_affected_seasons_share(df)
    out['save_rate_trend_slope'] = _save_rate_trend_slope(df)
    out['tier_change_at_move'] = _tier_change_at_move(df)
    out['long_pass_share_s1'] = _long_pass_share_s1(df)
    out['minutes_per_appearance_s1'] = _minutes_per_appearance_s1(df)
    return out