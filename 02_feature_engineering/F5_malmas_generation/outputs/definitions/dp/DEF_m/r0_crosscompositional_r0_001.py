def _get_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_matrix(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    mat = np.column_stack([_get_col(df, c).to_numpy(dtype="float64") for c in cols])
    return mat


def _row_trend_normalised(mat):
    out = np.full(mat.shape[0], np.nan, dtype="float64")
    x_all = np.arange(1, mat.shape[1] + 1, dtype="float64")
    for i in range(mat.shape[0]):
        row = mat[i]
        mask = ~np.isnan(row)
        if mask.sum() < 2:
            continue
        x = x_all[mask]
        y = row[mask]
        xm = x.mean()
        ym = y.mean()
        denom = np.sum((x - xm) ** 2)
        if denom == 0 or ym == 0 or np.isnan(ym):
            continue
        slope = np.sum((x - xm) * (y - ym)) / denom
        out[i] = slope / ym
    return out


def _row_std_observed(mat):
    out = np.full(mat.shape[0], np.nan, dtype="float64")
    for i in range(mat.shape[0]):
        row = mat[i]
        vals = row[~np.isnan(row)]
        if vals.size < 2:
            continue
        out[i] = np.std(vals, ddof=0)
    return out


def generate_derived_features(df):
    result = {}

    # 1. aerial duels won per 90
    apm = _get_col(df, "Aerial duels per 90_s1")
    awp = _get_col(df, "Aerial duels won, %_s1")
    result["aerial_duels_won_per_90_s1"] = apm * awp / 100.0

    # 2. possession-adjusted interceptions trend
    pai_mat = _slot_matrix(df, "PAdj Interceptions")
    result["padj_interceptions_trend_over_observed"] = _row_trend_normalised(pai_mat)

    # 3. defensive duel win consistency
    ddw_mat = _slot_matrix(df, "Defensive duels won, %")
    result["defensive_duel_win_consistency"] = _row_std_observed(ddw_mat)

    # 4. foul rate per defensive duel
    fouls = _get_col(df, "Fouls per 90_s1")
    dd90 = _get_col(df, "Defensive duels per 90_s1")
    ratio = fouls / dd90.where(dd90 != 0)
    result["foul_rate_per_defensive_duel_s1"] = ratio

    # 5. league step adjusted duel success
    tier_s1 = _get_col(df, "tier_s1")
    tier_d = _get_col(df, "tier_d")
    result["league_step_adjusted_duel_success_s1"] = (
        (tier_s1 - tier_d) * _get_col(df, "Defensive duels won, %_s1") / 100.0
    )

    # 6. completed progressive passes per 90
    ppp = _get_col(df, "Progressive passes per 90_s1")
    app = _get_col(df, "Accurate progressive passes, %_s1")
    result["completed_progressive_passes_per_90_s1"] = ppp * app / 100.0

    # 7. availability adjusted minutes
    minutes = _get_col(df, "minutes_s1")
    inj = _get_col(df, "inj_days_out_s1")
    avail_factor = (1.0 - inj / 365.0).clip(lower=0)
    result["availability_adjusted_minutes_s1"] = minutes * avail_factor

    # 8. destination club uplift
    club_tier_s1 = _get_col(df, "club_tier_s1")
    club_tier_d = _get_col(df, "club_tier_d")
    result["destination_club_uplift"] = (club_tier_s1 - club_tier_d) + (tier_s1 - tier_d)

    # 9. defensive intervention rate
    icp = _get_col(df, "Interceptions per 90_s1")
    slt = _get_col(df, "Sliding tackles per 90_s1")
    shb = _get_col(df, "Shots blocked per 90_s1")
    result["defensive_intervention_rate_s1"] = icp + slt + shb

    return pd.DataFrame(result, index=df.index)