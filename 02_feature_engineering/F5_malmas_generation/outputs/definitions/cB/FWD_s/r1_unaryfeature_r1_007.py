def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # height_stature_band
    if 'height' in df.columns:
        h = pd.to_numeric(df['height'], errors='coerce')
        band = pd.Series(np.nan, index=df.index, dtype=object)
        band[h < 175] = 'short'
        band[(h >= 175) & (h <= 185)] = 'average'
        band[h > 185] = 'tall'
        out['height_stature_band'] = band
    else:
        out['height_stature_band'] = pd.Series(np.nan, index=df.index, dtype=object)

    # foot_is_left
    if 'foot' in df.columns:
        f = df['foot'].astype(str).str.strip().str.lower()
        is_left = pd.Series(np.nan, index=df.index, dtype=float)
        is_left[f == 'left'] = 1.0
        is_left[f.isin(['right', 'both'])] = 0.0
        is_left[df['foot'].isna()] = np.nan
        out['foot_is_left'] = is_left
    else:
        out['foot_is_left'] = pd.Series(np.nan, index=df.index, dtype=float)

    # serious_injury_spell_flag
    if 'inj_max_days' in df.columns:
        d = pd.to_numeric(df['inj_max_days'], errors='coerce')
        flag = pd.Series(np.nan, index=df.index, dtype=float)
        flag[(d >= 0) & (d < 90)] = 0.0
        flag[d >= 90] = 1.0
        out['serious_injury_spell_flag'] = flag
    else:
        out['serious_injury_spell_flag'] = pd.Series(np.nan, index=df.index, dtype=float)

    return out[['height_stature_band', 'foot_is_left', 'serious_injury_spell_flag']]