"""Partition-guarded access to the population for classical development (methodology §8.4, §5.3).

Until the classical index is frozen (a FREEZE.json with a hash exists in the development folder),
evaluation-partition rows cannot be loaded. Every classical step loads data through this module.
"""
import json
import sys
from pathlib import Path

import pandas as pd

PLI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLI))
import config as C  # noqa: E402

DEV_ROOT = PLI.parent / "PL_CLASSICAL_DEVELOPMENT_STEP"
FREEZE_FILE = DEV_ROOT / "FREEZE.json"

BLOCKED_PREFIXES = ("mv_", "tm_prior_", "inj_", "PL_", "pl_", "B61_")
BLOCKED_NAMES = {"Contract expires", "sq_wmean", "LEVEL"}


def frozen():
    if not FREEZE_FILE.exists():
        return False
    return bool(json.loads(FREEZE_FILE.read_text(encoding="utf-8")).get("classical_sha256"))


def load(partitions=("development",), columns=None):
    partitions = tuple(partitions)
    if "evaluation" in partitions and not frozen():
        raise PermissionError("Evaluation-partition rows are locked until the classical index is frozen "
                              f"({FREEZE_FILE} with a classical_sha256).")
    pop = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=columns)
    bad = [c for c in pop.columns if c.startswith(BLOCKED_PREFIXES) or c in BLOCKED_NAMES]
    if bad:
        raise RuntimeError(f"Firewall: blocked columns present in construction input: {bad}")
    part = pd.read_parquet(C.DATA / "PARTITIONS.parquet", columns=["pid", "partition"])
    pop = pop.merge(part, on="pid", how="left")
    pop = pop[pop["scoreable"] & pop["partition"].isin(partitions)].reset_index(drop=True)
    return pop
