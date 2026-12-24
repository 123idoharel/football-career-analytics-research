"""Step 3.4 — configuration selection on the 1,200 configuration-development observations (§6.6–6.7, rule L15).

baseline, E1 and E2, two passes each; the combined configuration E1E2 only if E1 and E2 are both beneficial.
Outputs (PL_LLM_DEVELOPMENT_STEP/3.4/): CONFIG_SCORES.csv, CONFIG_METRICS.csv, CONFIG_CELLS.csv, SELECTED.json,
STEP_3_4_REPORT.md. Model per the pilot gate (3.3/GATE.json).
"""
import json

import numpy as np
import pandas as pd

import api
from common import C, ROOT, md
from metrics import icc21, within_cell_spearman, neighbour_deviation
from obs import load_obs, load_refs
from scoring import items, collect

OUT = ROOT / "3.4"
ORDER = ["baseline", "E2", "E1", "E1E2"]          # simplicity order for ties (L15)
TAGS = {"baseline": "CB", "E1": "CR", "E2": "CP", "E1E2": "CRP"}
TOL = dict(icc=0.02, rho=0.02, nb=1.0)


def run(cfg, d, refs, model):
    it = []
    for rep in (1, 2):
        it += items(d, cfg, TAGS[cfg], rep, refs=refs, model=model)
    pos = dict(zip(d.pid + "_" + d.season.astype(int).astype(str), d.position_group))
    it.sort(key=lambda x: pos["-".join(x[0].split("-")[1:-1])])
    res = api.run_batch(f"config_{cfg}", it)
    res = api.retry_failed(f"config_{cfg}", it, res)
    return collect(res).assign(config=cfg)


def evaluate(s, d):
    meta = d.assign(obs=d.pid + "_" + d.season.astype(int).astype(str))
    W = s.pivot_table(index="obs", columns="rep", values="score")
    m = meta.set_index("obs").join(W.mean(axis=1).rename("score"))
    cells = within_cell_spearman(m.reset_index())
    return dict(icc=icc21(W[[1, 2]].dropna().to_numpy()), rho=float(cells.rho.mean()),
                nb=neighbour_deviation(m.reset_index()), sd=float(m.score.std()),
                iqr=float(m.score.quantile(.75) - m.score.quantile(.25)), flat_cells=int((cells.sd < 3).sum()),
                n_cells=len(cells), valid=float(s.schema_ok.mean()), econ=int(s.econ_leak.sum()),
                cost=float(s.cost_usd.sum())), cells


def beneficial(m, base):
    better = [m["icc"] > base["icc"], m["rho"] > base["rho"], m["nb"] < base["nb"]]
    worse = [m["icc"] < base["icc"] - TOL["icc"], m["rho"] < base["rho"] - TOL["rho"], m["nb"] > base["nb"] + TOL["nb"]]
    return sum(better) >= 2 and not any(worse)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    gate = json.loads((ROOT / "3.3" / "GATE.json").read_text())
    model = gate["model"]
    dev = pd.read_parquet(C.DATA / "DEV_SAMPLES.parquet")
    d = load_obs(dev[dev.set == "configuration_development"])
    refs = load_refs()
    scores, metrics, cells = [], {}, []
    for cfg in ("baseline", "E1", "E2"):
        s = run(cfg, d, refs, model)
        scores.append(s)
        metrics[cfg], c = evaluate(s, d)
        cells.append(c.assign(config=cfg))
    ben = {c: beneficial(metrics[c], metrics["baseline"]) for c in ("E1", "E2")}
    if ben["E1"] and ben["E2"]:
        s = run("E1E2", d, refs, model)
        scores.append(s)
        metrics["E1E2"], c = evaluate(s, d)
        cells.append(c.assign(config="E1E2"))
        ben["E1E2"] = beneficial(metrics["E1E2"], metrics["baseline"])
    M = pd.DataFrame(metrics).T
    M["beneficial_vs_baseline"] = [ben.get(c, None) for c in M.index]
    cand = ["baseline"] + [c for c, b in ben.items() if b]
    R = M.loc[cand]
    rank = R.icc.rank(ascending=False) + R.rho.rank(ascending=False) + R.nb.rank()
    final = sorted(cand, key=lambda c: (rank[c], ORDER.index(c)))[0]
    M["rank_sum_among_candidates"] = rank
    pd.concat(scores).to_csv(OUT / "CONFIG_SCORES.csv", index=False, encoding="utf-8-sig")
    M.to_csv(OUT / "CONFIG_METRICS.csv", encoding="utf-8-sig")
    pd.concat(cells).to_csv(OUT / "CONFIG_CELLS.csv", index=False)
    sel = dict(final_configuration=final, model=model, candidates=cand, beneficial=ben,
               rule="L15: beneficial = improves >= 2 of (ICC, within-cell Spearman, neighbour deviation) and none "
                    "worsens beyond tolerance; final = best rank sum among baseline + beneficial (ties -> simpler)")
    (OUT / "SELECTED.json").write_text(json.dumps(sel, indent=1))
    rep = ["# Step 3.4 — configuration selection (§6.6–6.7, rule L15)", "",
           f"1,200 configuration-development observations, two passes per configuration, model `{model}`. "
           "Evaluation sample untouched; market value not used.", "",
           md(M.round(3)), "",
           "- icc: two-pass ICC(2,1) (§9.1a) · rho: mean within position × tier Spearman with the equal-weight raw "
           "core composite (§9.4) · nb: mean absolute score gap to the 10 nearest raw-metric neighbours (§9.1b) · "
           "flat_cells: cells with SD < 3", "",
           f"**Final configuration: {final}**"]
    (OUT / "STEP_3_4_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
