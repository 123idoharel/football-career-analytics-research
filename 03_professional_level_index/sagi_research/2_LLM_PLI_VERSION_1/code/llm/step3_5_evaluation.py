"""Step 3.5 — score the evaluation sample under the final configuration (§11.1 step 18, decision L16).

Outputs (PL_LLM_DEVELOPMENT_STEP/3.5/): EVAL_SCORES.csv (one row per call), STEP_3_5_REPORT.md.
"""
import json

import pandas as pd

import api
from common import C, ROOT, md
from metrics import icc21
from obs import load_obs, load_refs
from scoring import items, collect

OUT = ROOT / "3.5"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    gate = json.loads((ROOT / "3.3" / "GATE.json").read_text())
    sel = json.loads((ROOT / "3.4" / "SELECTED.json").read_text())
    cfg, model, passes = sel["final_configuration"], sel["model"], gate["passes"]
    d = load_obs(pd.read_parquet(C.DATA / "SAMPLE.parquet"))
    refs = load_refs()
    it = []
    for rep in range(1, passes + 1):
        it += items(d, cfg, "E", rep, refs=refs, model=model)
    pos = dict(zip(d.pid + "_" + d.season.astype(int).astype(str), d.position_group))
    it.sort(key=lambda x: pos["-".join(x[0].split("-")[1:-1])])
    print(f"evaluation: {len(it)} requests, configuration {cfg}, model {model}, passes {passes}")
    res = api.run_batch("evaluation", it)
    res = api.retry_failed("evaluation", it, res)
    s = collect(res).assign(config=cfg)
    s.to_csv(OUT / "EVAL_SCORES.csv", index=False, encoding="utf-8-sig")
    W = s.pivot_table(index="obs", columns="rep", values="score")
    lines = ["# Step 3.5 — evaluation sample scoring", "",
             f"- observations: {len(d):,}; configuration **{cfg}**; model `{model}`; passes: {passes}",
             f"- calls: {len(s):,}; schema-valid first attempt: {(s.schema_ok & ~s.retried).mean():.2%}; "
             f"valid after one retry: {s.schema_ok.mean():.2%}",
             f"- economic-leakage hits: {int(s.econ_leak.sum())}",
             f"- cost: ${s.cost_usd.sum():.2f}"]
    if passes == 2:
        lines.append(f"- two-pass ICC(2,1): {icc21(W[[1, 2]].dropna().to_numpy()):.3f}")
    (OUT / "STEP_3_5_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
