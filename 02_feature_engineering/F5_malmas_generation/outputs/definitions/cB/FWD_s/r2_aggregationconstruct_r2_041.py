def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(numerator, denominator):
    return numerator / denominator.where(denominator > 0)


def _mv_log_z(df):
    cols = ["mv_end_eur", "tier", "club_tier"]
    if not all(c in df.columns for c in cols):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mv = _numeric(df, "mv_end_eur")
    lg = np.log(mv.where(mv > 0))
    keys = [df["tier"].astype("object"), df["club_tier"].astype("object")]
    grp = lg.groupby(keys, dropna=False)
    mean = grp.transform("mean")
    sd = grp.transform("std")
    z = (lg - mean) / sd.where(sd > 0)
    return z.astype("float64")


def _pair_product_over_100(df, col_a, col_b):
    if not all(c in df.columns for c in [col_a, col_b]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return _numeric(df, col_a) * _numeric(df, col_b) / 100


def _pair_ratio(df, num_col, den_col):
    if not all(c in df.columns for c in [num_col, den_col]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return _safe_ratio(_numeric(df, num_col), _numeric(df, den_col))


def _creation_share(df):
    if not all(c in df.columns for c in ["xA per 90", "xG per 90"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    xa = _numeric(df, "xA per 90")
    xg = _numeric(df, "xG per 90")
    return _safe_ratio(xa, xa + xg)


def _injury_per_1000(df):
    if not all(c in df.columns for c in ["inj_days_out", "minutes"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    inj = _numeric(df, "inj_days_out")
    mins = _numeric(df, "minutes")
    return _safe_ratio(inj, mins) * 1000


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["log_mv_end_z_within_tier_club_tier"] = _mv_log_z(df)
    out["successful_progressive_passes_per90"] = _pair_product_over_100(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )
    out["creation_share_of_expected_output"] = _creation_share(df)
    out["successful_crosses_per90"] = _pair_product_over_100(
        df, "Crosses per 90", "Accurate crosses, %"
    )
    out["long_ball_target_share"] = _pair_ratio(
        df, "Received long passes per 90", "Received passes per 90"
    )
    out["progressive_run_per_dribble"] = _pair_ratio(
        df, "Progressive runs per 90", "Dribbles per 90"
    )
    out["injury_days_per_1000_minutes"] = _injury_per_1000(df)
    out["fouls_drawn_to_committed_ratio"] = _pair_ratio(
        df, "Fouls suffered per 90", "Fouls per 90"
    )
    return out