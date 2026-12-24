"""Step 2.6 — map the selected latent composite to 0-100, with 90% intervals (§7.1, §4.7; D16).

Anchors fitted on CALIBRATION rows only. Outputs (PL_CLASSICAL_DEVELOPMENT_STEP/2.6/):
  MAPPING.csv                  per position: the four anchor latent values and their scores
  DEV_CAL_SCORES.parquet       latent, SE, score and 90% interval for development + calibration rows
  STEP_2_6_REPORT.md
"""
import json

import numpy as np
import pandas as pd

from common import ROOT, POSITIONS, md
from composite import build_composite, map_scores, position_contexts, ANCHOR_SCORES

OUT = ROOT / "2.6"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sel = json.loads((ROOT / "2.5" / "SELECTED.json").read_text(encoding="utf-8"))
    W = pd.read_csv(ROOT / "2.5" / "WEIGHTS.csv")
    df = pd.read_parquet(ROOT / "2.3" / "SHRUNK_BLOCKS.parquet")
    lat, se = build_composite(df, W, position_contexts(sel), sel["scheme"])
    df["latent"], df["latent_se"] = lat, se

    rows = []
    score = np.full(len(df), np.nan)
    lo = np.full(len(df), np.nan)
    hi = np.full(len(df), np.nan)
    for pos in POSITIONS:
        cal = df[(df.split == "calibration") & (df.position_group == pos)]
        reg = cal[cal["Minutes played"] >= 1800]
        t1 = reg[reg.tier == 1]
        a = [cal.latent.quantile(0.05), reg.latent.median(), t1.latent.median(), t1.latent.quantile(0.99)]
        assert np.all(np.diff(a) > 0), (pos, a)
        for name, v, s, n in zip(["p05_all", "median_regulars", "median_T1_regulars", "p99_T1_regulars"], a,
                                 ANCHOR_SCORES, [len(cal), len(reg), len(t1), len(t1)]):
            rows.append(dict(position_group=pos, anchor=name, latent=v, score=s, n_calibration_rows=n))
        m = (df.position_group == pos).to_numpy()
        score[m] = map_scores(lat[m], a)
        lo[m] = map_scores(lat[m] - 1.645 * se[m], a)
        hi[m] = map_scores(lat[m] + 1.645 * se[m], a)
    mp = pd.DataFrame(rows)
    mp.to_csv(OUT / "MAPPING.csv", index=False)
    df["score"], df["score_lo90"], df["score_hi90"] = score, lo, hi
    keep = ["pid", "season", "partition", "split", "position_group", "competition", "tier", "period",
            "Minutes played", "Age", "latent", "latent_se", "score", "score_lo90", "score_hi90"]
    df[keep].to_parquet(OUT / "DEV_CAL_SCORES.parquet", index=False)

    cal = df[df.split == "calibration"]
    bands = pd.cut(cal.score, [-0.01, 30, 45, 60, 75, 90, 100], labels=["0-30", "30-45", "45-60", "60-75", "75-90", "90-100"])
    q = cal.groupby(["position_group", "tier"]).score.describe(percentiles=[.1, .5, .9])[["count", "10%", "50%", "90%"]]
    width = (cal.score_hi90 - cal.score_lo90)
    rep = ["# Step 2.6 — 0-100 mapping and intervals (D16)", "",
           f"Selected configuration: context **{position_contexts(sel)}**, weights **{sel['scheme']}**. "
           "Anchors fitted on calibration rows only.", "",
           "## Anchors", "", md(mp.round(4), index=False), "",
           "## Calibration rows — score by position and tier", "", md(q.round(1)), "",
           "## Calibration rows — share in each verbal band", "",
           md(pd.crosstab(cal.position_group, bands, normalize="index").round(3)), "",
           "## 90% interval width (score points), calibration rows", "",
           md(cal.assign(w=width, mb=pd.cut(cal["Minutes played"], [449, 900, 1800, 2700, 10 ** 6],
                                              labels=["450-900", "900-1800", "1800-2700", "2700+"]))
              .groupby(["position_group", "mb"]).w.median().unstack().round(1))]
    (OUT / "STEP_2_6_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
