def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    nan_col = pd.Series(np.nan, index=df.index, dtype="float64")

    if all(c in df.columns for c in ["Long passes per 90", "Passes per 90",
                                     "Accurate short / medium passes, %", "Accurate long passes, %"]):
        out["directness_weighted_build_up_accuracy_gap"] = (
            pd.to_numeric(df["Long passes per 90"], errors="coerce").astype("float64")
            / pd.to_numeric(df["Passes per 90"], errors="coerce").astype("float64").where(
                pd.to_numeric(df["Passes per 90"], errors="coerce") > 0)
        ) * (
            pd.to_numeric(df["Accurate short / medium passes, %"], errors="coerce").astype("float64")
            - pd.to_numeric(df["Accurate long passes, %"], errors="coerce").astype("float64")
        )
    else:
        out["directness_weighted_build_up_accuracy_gap"] = nan_col

    if all(c in df.columns for c in ["Aerial duels per 90", "Aerial duels won, %"]):
        out["completed_aerial_duels_per_90"] = (
            pd.to_numeric(df["Aerial duels per 90"], errors="coerce").astype("float64")
            * pd.to_numeric(df["Aerial duels won, %"], errors="coerce").astype("float64") / 100
        )
    else:
        out["completed_aerial_duels_per_90"] = nan_col

    if all(c in df.columns for c in ["Average long pass length, m", "Long passes per 90"]):
        out["long_ball_distance_per_90"] = (
            pd.to_numeric(df["Average long pass length, m"], errors="coerce").astype("float64")
            * pd.to_numeric(df["Long passes per 90"], errors="coerce").astype("float64")
        )
    else:
        out["long_ball_distance_per_90"] = nan_col

    if all(c in df.columns for c in ["Vertical passes per 90", "Forward passes per 90"]):
        fwd = pd.to_numeric(df["Forward passes per 90"], errors="coerce").astype("float64")
        out["vertical_share_of_forward_passes"] = (
            pd.to_numeric(df["Vertical passes per 90"], errors="coerce").astype("float64")
            / fwd.where(fwd > 0)
        )
    else:
        out["vertical_share_of_forward_passes"] = nan_col

    if all(c in df.columns for c in ["Save rate, %", "Shots against per 90"]):
        out["saves_per_90"] = (
            pd.to_numeric(df["Save rate, %"], errors="coerce").astype("float64")
            * pd.to_numeric(df["Shots against per 90"], errors="coerce").astype("float64") / 100
        )
    else:
        out["saves_per_90"] = nan_col

    if all(c in df.columns for c in ["tier", "club_tier", "minutes"]):
        tier = pd.to_numeric(df["tier"], errors="coerce").astype("float64")
        club_tier = pd.to_numeric(df["club_tier"], errors="coerce").astype("float64")
        minutes = pd.to_numeric(df["minutes"], errors="coerce").astype("float64")
        out["level_weighted_minutes"] = minutes * (32 - ((tier - 1) * 4 + club_tier)) / 31
    else:
        out["level_weighted_minutes"] = nan_col

    if all(c in df.columns for c in ["clean_sheet_rate", "Save rate, %"]):
        clean = pd.to_numeric(df["clean_sheet_rate"], errors="coerce").astype("float64")
        save = pd.to_numeric(df["Save rate, %"], errors="coerce").astype("float64")
        out["clean_sheet_conversion_per_save_rate"] = clean / (save / 100).where(save > 0)
    else:
        out["clean_sheet_conversion_per_save_rate"] = nan_col

    return out