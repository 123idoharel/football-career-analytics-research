def _safe_divide(numerator, denominator):
    num = pd.to_numeric(numerator, errors="coerce").astype(float)
    den = pd.to_numeric(denominator, errors="coerce").astype(float)
    den = den.where(den != 0)
    return num / den


def build_features(df):
    out = pd.DataFrame(index=df.index)

    required_columns = [
        "Deep completed crosses per 90",
        "Crosses per 90",
    ]
    missing_columns = [c for c in required_columns if c not in df.columns]

    if missing_columns:
        out["deep_cross_completion_share"] = np.nan
        return out

    out["deep_cross_completion_share"] = _safe_divide(
        df["Deep completed crosses per 90"],
        df["Crosses per 90"],
    )

    return out