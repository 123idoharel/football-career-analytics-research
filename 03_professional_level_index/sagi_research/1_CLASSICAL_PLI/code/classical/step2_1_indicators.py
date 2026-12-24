"""Step 2.1 — indicator transformation and orientation (methodology §4.2).

Pre-specified rules (fixed before any result is examined):

  Percentages (PCT) and clean_sheet_rate
      attempts n  = partner per-90 x minutes / 90   (Penalty conversion: Penalties taken; clean_sheet_rate: Matches)
      successes s = pct/100 x n
      value       = logit( (s + a*p0) / (n + a) ),  a = 2 pseudo-attempts, p0 = position-level pooled rate (development)
      n == 0 or pct undefined -> NaN (never 0). Light smoothing only, to keep the logit finite at 0% / 100%;
      reliability shrinkage proper is step 2.3, so it is not done twice. n is kept for step 2.3.
  Rates (PER90, PADJ), averages (AVG), Penalties taken (converted to per 90)
      transform chosen per (position, metric) among identity, sqrt, log(x + c) with c = 0.5 x median of the
      positive values, by minimum |skewness| on development rows. Metrics with negative values: identity only.
      A transform is only adopted over identity if it reduces |skewness| by at least 0.25 (prefer simple).
  Direction
      +1 higher is better, -1 lower is better, 0 no level direction (style / role / exposure).
      PROPOSAL for researcher sign-off; recorded, not applied to the stored values (applied in step 2.2).

Fitting uses development rows only. Values are written for development and calibration rows; evaluation
rows are transformed by the same frozen spec at freeze time.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_population import SETS, FAMILY, PARTNER   # noqa: E402
import data_access as D                               # noqa: E402

OUT = D.DEV_ROOT / "2.1"
PSEUDO = 2.0
MIN_SKEW_GAIN = 0.25

# ---- direction proposal -------------------------------------------------------------------------
# (direction, note). GK-specific overrides below.
DIRECTION = {
    # finishing / shooting
    "Goals per 90": (1, ""), "Non-penalty goals per 90": (1, ""), "Head goals per 90": (1, ""),
    "xG per 90": (1, "chance quality and volume"), "Shots per 90": (1, "volume"),
    "Shots on target, %": (1, ""), "Goal conversion, %": (1, ""), "Touches in box per 90": (1, ""),
    # creation
    "xA per 90": (1, ""), "Assists per 90": (1, ""), "Key passes per 90": (1, ""),
    "Shot assists per 90": (1, ""), "Second assists per 90": (1, ""), "Third assists per 90": (1, ""),
    "Smart passes per 90": (1, ""), "Accurate smart passes, %": (1, ""),
    "Through passes per 90": (1, ""), "Accurate through passes, %": (1, ""),
    "Deep completions per 90": (1, ""), "Passes to penalty area per 90": (1, ""),
    "Accurate passes to penalty area, %": (1, ""),
    # crossing: volume is role, accuracy is quality
    "Crosses per 90": (0, "role/style volume"), "Accurate crosses, %": (1, ""),
    "Crosses from left flank per 90": (0, "role/side"), "Accurate crosses from left flank, %": (1, ""),
    "Crosses from right flank per 90": (0, "role/side"), "Accurate crosses from right flank, %": (1, ""),
    "Crosses to goalie box per 90": (0, "role/style"), "Deep completed crosses per 90": (1, ""),
    # passing
    "Passes per 90": (1, "involvement"), "Accurate passes, %": (1, ""),
    "Short / medium passes per 90": (0, "style"), "Accurate short / medium passes, %": (1, ""),
    "Long passes per 90": (0, "style"), "Accurate long passes, %": (1, ""),
    "Forward passes per 90": (1, "forward intent"), "Accurate forward passes, %": (1, ""),
    "Back passes per 90": (0, "style"), "Accurate back passes, %": (1, "low information"),
    "Vertical passes per 90": (1, "forward intent"), "Accurate vertical passes, %": (1, ""),
    "Average pass length, m": (0, "style"), "Average long pass length, m": (0, "style"),
    "Received passes per 90": (1, "involvement"), "Received long passes per 90": (0, "style/role"),
    # progression / carrying
    "Progressive passes per 90": (1, ""), "Accurate progressive passes, %": (1, ""),
    "Passes to final third per 90": (1, ""), "Accurate passes to final third, %": (1, ""),
    "Progressive runs per 90": (1, ""), "Accelerations per 90": (1, ""),
    "Dribbles per 90": (1, "volume"), "Successful dribbles, %": (1, ""),
    # defending / duels
    "PAdj Interceptions": (1, ""), "PAdj Sliding tackles": (1, "can signal late defending"),
    "Interceptions per 90": (1, ""), "Sliding tackles per 90": (1, "can signal late defending"),
    "Shots blocked per 90": (1, "team-exposure dependent"),
    "Successful defensive actions per 90": (1, ""),
    "Duels per 90": (0, "involvement/exposure"), "Duels won, %": (1, ""),
    "Defensive duels per 90": (0, "team-exposure dependent"), "Defensive duels won, %": (1, ""),
    "Offensive duels per 90": (0, "role"), "Offensive duels won, %": (1, ""),
    "Aerial duels per 90": (0, "role/style"), "Aerial duels won, %": (1, ""),
    # discipline
    "Fouls per 90": (-1, ""), "Fouls suffered per 90": (0, "partly skill, partly role"),
    "Yellow cards per 90": (-1, ""),
    "Successful attacking actions per 90": (1, ""),
    # FWD extras
    "Penalty conversion, %": (1, "defined for ~28% of forward-seasons"),
    "Penalties taken": (0, "role (designated taker)"),
}
GK_DIRECTION = {
    "Save rate, %": (1, ""), "Prevented goals per 90": (1, "post-shot quality"),
    "Conceded goals per 90": (-1, "team-confounded"), "xG against per 90": (0, "team exposure"),
    "clean_sheet_rate": (1, "team-confounded"), "Shots against per 90": (0, "team exposure"),
    "Exits per 90": (1, "sweeping / command"), "Back passes received as GK per 90": (0, "team style"),
    "Aerial duels per 90": (1, "command of area"), "Aerial duels won, %": (1, ""),
    "Passes per 90": (0, "team style"), "Forward passes per 90": (0, "team style"),
    "Vertical passes per 90": (0, "team style"), "Successful defensive actions per 90": (1, ""),
}


def direction(pos, m):
    if pos == "GK" and m in GK_DIRECTION:
        return GK_DIRECTION[m]
    return DIRECTION[m]


def md(df, index=True):
    """Markdown table without the optional 'tabulate' dependency."""
    d = df.reset_index() if index else df
    head = "| " + " | ".join(map(str, d.columns)) + " |"
    sep = "|" + "---|" * len(d.columns)
    body = ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |" for r in d.itertuples(index=False)]
    return "\n".join([head, sep] + body)


def skew(x):
    x = x[np.isfinite(x)]
    return float(pd.Series(x).skew()) if len(x) > 2 else np.nan


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dev = D.load(("development",))
    allrows = D.load(("development", "calibration"))
    mins = allrows["Minutes played"].astype(float)

    spec, values, attempts = [], {}, {}
    for pos in ["GK", "DEF", "MID", "FWD"]:
        dmask = dev["position_group"] == pos
        amask = (allrows["position_group"] == pos).to_numpy()
        dmins = dev.loc[dmask, "Minutes played"].astype(float)
        for m, fam in SETS[pos]:
            d, note = direction(pos, m)
            row = dict(position_group=pos, metric=m, family=fam, direction=d, direction_note=note)
            if fam == "PCT" or m == "clean_sheet_rate":
                # attempts and successes
                def att(df, mn):
                    if m == "clean_sheet_rate":
                        return df["Matches played"].astype(float)
                    partner = PARTNER[m]
                    if FAMILY.get(partner) == "ACC":
                        return df[partner].astype(float)
                    return df[partner].astype(float) * mn / 90

                def succ(df, n):
                    if m == "clean_sheet_rate":
                        return df["Clean sheets"].astype(float)
                    return df[m].astype(float) / 100 * n

                n_d = att(dev[dmask], dmins)
                s_d = succ(dev[dmask], n_d)
                ok = (n_d > 0) & s_d.notna()
                p0 = s_d[ok].sum() / n_d[ok].sum()
                sub = allrows[amask]
                n_a = att(sub, mins[amask])
                s_a = succ(sub, n_a)
                v = np.log((s_a + PSEUDO * p0) / (n_a - s_a + PSEUDO * (1 - p0)))
                v = v.where((n_a > 0) & s_a.notna())
                key = (pos, m)
                values[key] = (np.where(amask)[0], v.to_numpy())
                attempts[key] = (np.where(amask)[0], n_a.where(n_a > 0).to_numpy())
                dv = np.log((s_d + PSEUDO * p0) / (n_d - s_d + PSEUDO * (1 - p0))).where(ok)
                row.update(transform="empirical_logit", param=round(p0, 6), pseudo_attempts=PSEUDO,
                           attempts_source=("Matches played" if m == "clean_sheet_rate" else PARTNER[m]),
                           skew_raw=round(skew(dev.loc[dmask, m].to_numpy(float)) if m in dev else np.nan, 3),
                           skew_transformed=round(skew(dv.to_numpy()), 3),
                           share_undefined_dev=round(1 - ok.mean(), 4))
            else:
                src = "Penalties taken"
                if m == "Penalties taken":
                    xd = dev.loc[dmask, src].astype(float) * 90 / dmins
                    xa = allrows.loc[amask, src].astype(float) * 90 / mins[amask]
                    row["note_unit"] = "converted to per 90"
                else:
                    xd = dev.loc[dmask, m].astype(float)
                    xa = allrows.loc[amask, m].astype(float)
                xdv = xd.to_numpy()
                cands = {"identity": (xdv, None)}
                if np.nanmin(xdv) >= 0:
                    pos_med = np.nanmedian(xdv[xdv > 0]) if (xdv > 0).any() else 1.0
                    c = 0.5 * pos_med
                    cands["sqrt"] = (np.sqrt(xdv), None)
                    cands["log"] = (np.log(xdv + c), c)
                sk = {k: abs(skew(v)) for k, (v, _) in cands.items()}
                best = min(sk, key=sk.get)
                if sk["identity"] - sk[best] < MIN_SKEW_GAIN:
                    best = "identity"
                c = cands[best][1]
                xav = xa.to_numpy()
                tv = {"identity": xav, "sqrt": np.sqrt(np.clip(xav, 0, None)),
                      "log": np.log(np.clip(xav, 0, None) + (c if c else 0))}[best]
                values[(pos, m)] = (np.where(amask)[0], tv)
                row.update(transform=best, param=(round(c, 6) if c else None),
                           skew_raw=round(skew(xdv), 3), skew_transformed=round(skew(cands[best][0]), 3),
                           share_undefined_dev=round(float(np.isnan(xdv).mean()), 4))
            row["n_dev_rows"] = int(dmask.sum())
            spec.append(row)

    spec = pd.DataFrame(spec)
    order = ["position_group", "metric", "family", "direction", "direction_note", "transform", "param",
             "pseudo_attempts", "attempts_source", "note_unit", "skew_raw", "skew_transformed",
             "share_undefined_dev", "n_dev_rows"]
    spec = spec.reindex(columns=order)
    spec.to_csv(OUT / "INDICATORS_SPEC.csv", index=False)

    # ---- transformed values: one column per metric (NaN where the metric is not in the row's set) --
    out = allrows[["pid", "season", "partition", "position_group", "competition", "tier",
                   "Minutes played"]].copy()
    metrics = list(dict.fromkeys(m for p in SETS for m, _ in SETS[p]))
    mat = np.full((len(out), len(metrics)), np.nan, dtype="float32")
    for (pos, m), (idx, v) in values.items():
        mat[idx, metrics.index(m)] = v
    tcols = pd.DataFrame(mat, columns=[f"T:{m}" for m in metrics])
    pct_metrics = list(dict.fromkeys(m for (p, m) in attempts))
    amat = np.full((len(out), len(pct_metrics)), np.nan, dtype="float32")
    for (pos, m), (idx, v) in attempts.items():
        amat[idx, pct_metrics.index(m)] = v
    acols = pd.DataFrame(amat, columns=[f"N:{m}" for m in pct_metrics])
    out = pd.concat([out.reset_index(drop=True), tcols, acols], axis=1)
    out.to_parquet(OUT / "INDICATORS_T.parquet", index=False)

    # ---- report -----------------------------------------------------------------------------------
    r = ["# Step 2.1 — indicator transformation", "",
         f"Rows transformed: {len(out):,} (development {int((out.partition == 'development').sum()):,}, "
         f"calibration {int((out.partition == 'calibration').sum()):,}); evaluation rows locked.",
         f"Parameters fitted on development rows only ({len(dev):,}).", "",
         "## Transform choices (231 assignments)", "",
         md(spec.groupby(["position_group", "transform"]).size().unstack(fill_value=0)), "",
         "## Direction proposal — needs sign-off", "",
         md(spec.groupby(["position_group", "direction"]).size().unstack(fill_value=0)), "",
         "Neutral (0) assignments:", ""]
    for pos in ["GK", "DEF", "MID", "FWD"]:
        z = spec[(spec.position_group == pos) & (spec.direction == 0)]
        r.append(f"- **{pos}**: " + "; ".join(f"{a} ({b})" for a, b in zip(z.metric, z.direction_note)))
    r += ["", "Lower-is-better (-1): " + "; ".join(sorted(set(spec.loc[spec.direction == -1, "metric"]))), "",
          "## Largest remaining |skewness| after transformation", "",
          md(spec.assign(a=spec.skew_transformed.abs()).sort_values("a", ascending=False)
          .head(10)[["position_group", "metric", "transform", "skew_raw", "skew_transformed"]], index=False),
          "", "## Undefined percentages on development rows (kept NaN, weight 0 downstream)", "",
          md(spec[spec.share_undefined_dev > 0.05].sort_values("share_undefined_dev", ascending=False)
          [["position_group", "metric", "share_undefined_dev"]], index=False)]
    (OUT / "STEP_2_1_REPORT.md").write_text("\n".join(r), encoding="utf-8")
    print("\n".join(r))


if __name__ == "__main__":
    main()
