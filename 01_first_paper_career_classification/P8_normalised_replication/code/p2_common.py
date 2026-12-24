"""
Shared helpers for Phase 2 (E11-E18) and Phase 3 (H2B): stage directories, the gate recorder, the persisted
E10 predictions, the frozen caveats. Builds on e10_common; standard library + numpy/pandas only, so the cheap
stages never load TensorFlow.

Every stage records its gates through Gates(stage): one row per assertion in logs/all_gates.csv
(stage, gate, expected, observed, verdict, note) and a readable logs/<STAGE>_gates.log. A HARD failure makes
Gates.finish() raise StageStop - the chain halts there and nothing downstream runs (instructions section 13).
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

from e10_common import (AUDIT, CKPT, CLASSES, E08_DIR, LABELS, OUT as E10_OUT, PACKAGE, RUN_DIR,  # noqa: F401
                        atomic_write_text, csv_text, load_spec, read_rows, sha256_file, sha_names, stem_of,
                        utc_now, write_json)

if os.environ.get("P2_TEST_RUN_DIR"):          # dry runs only: a synthetic run tree, never the real one
    RUN_DIR = Path(os.environ["P2_TEST_RUN_DIR"])
    E10_OUT = RUN_DIR / "e10_final_models"
    AUDIT = RUN_DIR / "audit"

E09_DIR = E08_DIR / "e09_cv_results"
E08_CV = E08_DIR / "e08_outer_cv"
D11 = RUN_DIR / "e11_overall_horizon"
D12 = RUN_DIR / "e12_algorithm_comparison"
D13 = RUN_DIR / "e13_h1"
D14 = RUN_DIR / "e14_shap"
D15 = RUN_DIR / "e15_h2"
D16 = RUN_DIR / "e16_misclassification"
D17 = RUN_DIR / "e17_statistics"
D18 = RUN_DIR / "e18_freeze"
RESULTS = D18 / "results"
DH2B = RUN_DIR / "h2b_market_valuation"
LABELS_DIR = RUN_DIR / "findings_labels"        # the researcher's interpretive labels, written between stages
GATE_LOG_DIR = RUN_DIR / "logs"
MODELING = CKPT / "e02_modeling_data" / "modeling"
E07_DIR = CKPT / "e07_feature_sets"

STRATA_CAVEAT = ("the held-out player population is identical across all four horizons, but a player who changes "
                 "position cohort may be evaluated by a different position-specific model at a later horizon - the "
                 "same individuals are compared, while the position/model strata are not necessarily fixed")
COHORT_CAVEAT = ("players whose position cohort changes between horizons mean this comparison involves changing "
                 "cohort composition.")
DESCRIPTIVE = "descriptive only"


class StageStop(RuntimeError):
    """A frozen PASS condition failed: STOP, diagnose, never work around it."""


class Gates:
    def __init__(self, stage):
        self.stage = stage
        self.rows = []

    def check(self, gate, ok, observed="", expected="", note="", hard=True):
        verdict = "PASS" if ok else ("FAIL" if hard else "WARN")
        self.rows.append({"stage": self.stage, "gate": gate, "expected": str(expected), "observed": str(observed),
                          "verdict": verdict, "note": note})
        return bool(ok)

    def record(self, gate, observed, note=""):
        self.rows.append({"stage": self.stage, "gate": gate, "expected": "", "observed": str(observed),
                          "verdict": "RECORDED", "note": note})

    @property
    def n_fail(self):
        return sum(r["verdict"] == "FAIL" for r in self.rows)

    def finish(self):
        """Persist, then raise StageStop on any hard failure."""
        GATE_LOG_DIR.mkdir(parents=True, exist_ok=True)
        allp = GATE_LOG_DIR / "all_gates.csv"
        hdr = ["utc", "stage", "gate", "expected", "observed", "verdict", "note"]
        old = [r for r in read_rows(allp) if r["stage"] != self.stage] if allp.exists() else []
        now = utc_now()
        rows = [[r.get("utc", ""), r["stage"], r["gate"], r["expected"], r["observed"], r["verdict"], r["note"]]
                for r in old] + [[now] + [r[k] for k in hdr[1:]] for r in self.rows]
        atomic_write_text(allp, csv_text(hdr, rows))
        lines = [f"{self.stage} GATES  {now}  (verdict | gate | observed | expected | note)"]
        lines += [f"{r['verdict']:8s} | {r['gate']} | {r['observed']} | {r['expected']} | {r['note']}"
                  for r in self.rows]
        npass = sum(r["verdict"] == "PASS" for r in self.rows)
        lines.append(f"-- {npass} PASS · {self.n_fail} FAIL · "
                     f"{sum(r['verdict'] == 'WARN' for r in self.rows)} WARN · "
                     f"{sum(r['verdict'] == 'RECORDED' for r in self.rows)} RECORDED")
        atomic_write_text(GATE_LOG_DIR / f"{self.stage}_gates.log", "\n".join(lines) + "\n")
        print(f"[{now}] {self.stage}: {npass} PASS, {self.n_fail} FAIL", flush=True)
        if self.n_fail:
            bad = [r for r in self.rows if r["verdict"] == "FAIL"]
            raise StageStop(f"{self.stage} STOP - {len(bad)} failed gate(s): "
                            + "; ".join(f"{r['gate']} (observed {r['observed']})" for r in bad[:5]))
        return npass


def fmt(v):
    """Full-precision text for a float; NaN for undefined."""
    if v is None:
        return ""
    if isinstance(v, (bool,)):
        return str(v)
    if isinstance(v, int):
        return str(v)
    v = float(v)
    return "NaN" if not math.isfinite(v) else repr(v)


def fnum(v):
    if v is None:
        return float("nan")
    v = str(v).strip()
    if v == "" or v.lower() in ("nan", "na", "none", "null"):
        return float("nan")
    return float(v)


def write_csv(path, header, rows):
    atomic_write_text(path, csv_text(header, [[fmt(x) if isinstance(x, float) else x for x in r] for r in rows]))


def sign_of(v):
    if v is None or not math.isfinite(v):
        return ""
    return "+" if v > 0 else ("-" if v < 0 else "0")


def spec_lists(spec):
    fo = spec["frozen_order"]
    return fo["positions"], fo["horizons"], fo["datasets"], fo["algorithms"], fo["shap_algorithms"]


def load_pred(ds, algo):
    """One persisted E10 test-prediction file, as a DataFrame with int ids and float probabilities."""
    import pandas as pd
    p = E10_OUT / "predictions" / f"{stem_of(ds, algo)}_test_pred.csv"
    df = pd.read_csv(p, dtype={"wyscout_id": "int64", "position": str, "horizon": str, "algorithm": str})
    return df


def split_manifest():
    import pandas as pd
    return pd.read_csv(os.environ.get("P2_TEST_MANIFEST") or (CKPT / "e04_split" / "SPLIT_MANIFEST.csv"))


def test_ids_by_dataset(man=None):
    man = split_manifest() if man is None else man
    t = man[man.split == "TEST"]
    return {d: sorted(int(i) for i in g.wyscout_id) for d, g in t.groupby("dataset_id")}


def final_sets():
    return json.loads((E07_DIR / "final_feature_sets.json").read_text(encoding="utf-8"))


def feature_set_checksums():
    """dataset_id -> (n, sha256) from E07 feature_set_checksums.txt."""
    out = {}
    for line in (E07_DIR / "feature_set_checksums.txt").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 3:
            out[parts[0]] = (int(parts[1]), parts[2])
    return out


def family_of(spec):
    return {f: fam for fam, v in spec["feature_family_map"]["families"].items() for f in v}


def require_labels(name):
    """The interpretive label for H1 / H2 / H2B, written by the researcher after reading the evidence. Its
    absence is not a failure: the chain pauses (exit code 3) until it exists."""
    p = LABELS_DIR / f"{name}.json"
    if not p.exists():
        print(f"AWAITING LABEL: {p} does not exist yet - the evidence is written; write the label, then rerun.",
              flush=True)
        sys.exit(3)
    return json.loads(p.read_text(encoding="utf-8"))


def quantiles(vals):
    """mean, median, q25, q75 with linear interpolation (numpy default)."""
    import numpy as np
    a = np.asarray([v for v in vals if v is not None and math.isfinite(v)], dtype=float)
    if a.size == 0:
        return (float("nan"),) * 4
    return (float(a.mean()), float(np.median(a)), float(np.percentile(a, 25)), float(np.percentile(a, 75)))


def mean_rank_desc(values):
    """Rank 1 = largest; exact ties share the MEAN rank. NaN values are tied with each other and placed after
    every numeric value (an undefined metric never outranks a defined one). Returns (ranks, n_tied)."""
    idx = list(range(len(values)))
    finite = [i for i in idx if math.isfinite(values[i])]
    nan = [i for i in idx if not math.isfinite(values[i])]
    order = sorted(finite, key=lambda i: -values[i])
    ranks, ties = [0.0] * len(values), [0] * len(values)
    pos = 1
    k = 0
    while k < len(order):
        j = k
        while j + 1 < len(order) and values[order[j + 1]] == values[order[k]]:
            j += 1
        r = (pos + pos + (j - k)) / 2.0
        for t in order[k:j + 1]:
            ranks[t], ties[t] = r, j - k + 1
        pos += j - k + 1
        k = j + 1
    if nan:
        r = (pos + pos + len(nan) - 1) / 2.0
        for t in nan:
            ranks[t], ties[t] = r, len(nan)
    return ranks, ties


def savefig(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)


def mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt
