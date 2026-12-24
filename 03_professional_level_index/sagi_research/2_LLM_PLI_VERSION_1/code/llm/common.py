"""Shared helpers for the LLM Professional Level Index (methodology §6, §7, §10; Phase 3).

FIREWALL (§5): nothing in pli/llm may read classical-index outputs (PL_CLASSICAL_DEVELOPMENT_STEP, pli/classical)
or any economic / operational-PL column. Data comes only from the Phase-1 files in pli/data.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PLI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLI))
import config as C                                  # noqa: E402
from build_population import SETS                   # noqa: E402

ROOT = PLI.parent / "PL_LLM_DEVELOPMENT_STEP"
POSITIONS = C.POSITIONS                             # GK, DEF, MID, FWD (four groups, researcher decision 2026-12-20)

FORBIDDEN = ("mv_", "tm_prior_", "inj_", "Contract", "PL_", "pl_", "B61_", "sq_wmean", "LEVEL", "fee", "wage",
             "Market value")
CONTEXT_COLS = ["pid", "season", "competition", "country", "tier", "position_group", "scoreable",
                "Minutes played", "Matches played", "Age", "Foot", "Height",
                "Primary position", "Primary position, %", "Secondary position", "Secondary position, %",
                "Third position", "Third position, %"]


def metric_names(pos):
    return [m for m, _ in SETS[pos]]


def all_metrics():
    seen = []
    for pos in POSITIONS:
        for m in metric_names(pos):
            if m not in seen:
                seen.append(m)
    return seen


def firewall(cols):
    bad = [c for c in cols if any(f.lower() in c.lower() for f in FORBIDDEN)]
    assert not bad, f"Firewall (§5.3): forbidden columns requested: {bad}"


def load_population(extra=()):
    cols = CONTEXT_COLS + [m for m in all_metrics() if m not in CONTEXT_COLS] + list(extra)
    firewall(cols)
    pop = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=cols)
    pop = pop[pop.scoreable].reset_index(drop=True)
    part = pd.read_parquet(C.DATA / "PARTITIONS.parquet", columns=["pid", "partition"])
    return pop.merge(part, on="pid", how="left")


def md(df, index=True):
    d = df.reset_index() if index else df
    cols = [str(c) for c in d.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in d.itertuples(index=False):
        out.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |")
    return "\n".join(out)
