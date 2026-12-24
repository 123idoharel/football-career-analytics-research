def derive_defensive_features(df):
    slots = [1, 2, 3, 4, 5]
    ratios = []
    for k in slots:
        ic_col = f"PAdj Interceptions_s{k}"
        da_col = f"Successful defensive actions per 90_s{k}"
        if ic_col not in df.columns or da_col not in df.columns:
            continue
        ic = pd.to_numeric(df[ic_col], errors="coerce")
        da = pd.to_numeric(df[da_col], errors="coerce")
        valid = ic.notna() & da.notna() & (da > 0)
        ratio = (ic / da.where(valid)).where(valid)
        ratios.append(ratio.rename(k))

    if not ratios:
        return pd.DataFrame(
            {"interception_share_of_defensive_actions_mean": pd.Series(np.nan, index=df.index, dtype="float64")},
            index=df.index,
        )

    ratio_df = pd.concat(ratios, axis=1)
    result = ratio_df.mean(axis=1, skipna=True)
    return pd.DataFrame(
        {"interception_share_of_defensive_actions_mean": result.astype("float64")},
        index=df.index,
    )