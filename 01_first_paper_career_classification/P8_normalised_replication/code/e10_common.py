"""
Light, dependency-free helpers shared by every E10 module: paths, the frozen spec, tie-break keys, atomic
writes, the from-disk validation / deletion of a Phase A pair. Standard library only, so the supervisor and
the pre-TEST gate never have to load TensorFlow.

The atomic acceptance unit of E10 is ONE (dataset_id, algorithm) PAIR (E10 instructions 5.7). Its stem is
<DATASET_ID>__<ALGO> (double underscore: a DATASET_ID itself contains underscores).
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN_DIR = HERE.parent                                           # SAGI_NORMALIZED_E10_E18/
PROJECT = RUN_DIR.parent
CKPT = PROJECT / "SAGI_NORMALIZED_E00_E07"                      # E00-E07 checkpoint, read-only
E08_DIR = PROJECT / "SAGI_NORMALIZED_E08_E09"                   # E08-E09 checkpoint, read-only, NOT consumed
PACKAGE = PROJECT / "SAGI_E10_E18_SEND_PACKAGE"
SPEC_PATH = PACKAGE / "spec" / "e10_e18_frozen_spec.json"
OUT = RUN_DIR / "e10_final_models"
AUDIT = RUN_DIR / "audit"
LOGS = OUT / "logs"
STOP_FILE = RUN_DIR / "STOP_REQUESTED"
MAX_ATTEMPTS = 3

IMB_RANK = {"smote": 0, "weight": 1}
RF_DEPTH_RANK = {10: 0, 20: 1, 50: 2, None: 3}
LABELS = [0, 1, 2]
CLASSES = ["Regular", "Elite", "Superstar"]
GRID_HEADER = ["dataset_id", "algorithm", "config_id", "grid_position", "imbalance", "hyperparameters",
               "inner_score"]


def utc_now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_names(names):
    return hashlib.sha256("\n".join(sorted(names)).encode("utf-8")).hexdigest()


def sha_ids(ids):
    """sha256 of a sorted id list, one signed integer per line - a compact fingerprint of a role."""
    return hashlib.sha256("\n".join("%d" % i for i in sorted(int(x) for x in ids)).encode("utf-8")).hexdigest()


def atomic_write_text(path, text):
    """tmp file + fsync + rename: a reader never sees a half-written file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def write_json(path, obj):
    atomic_write_text(path, json.dumps(obj, indent=2, ensure_ascii=False, default=str) + "\n")


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def stem_of(ds, algo):
    return f"{ds}__{algo}"


def parse_stem(stem):
    ds, algo = stem.split("__")
    return ds, algo


def load_spec():
    with open(SPEC_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def all_pairs(spec):
    """(dataset, algorithm) in the frozen order: dataset, then algorithm."""
    return [(d, a) for d in spec["frozen_order"]["datasets"] for a in spec["frozen_order"]["algorithms"]]


def tie_break_key(algo, hp, imb, gp):
    """EXECUTION_FROM_POOLS.md E08 section 5 / PLAN 13.2 - typed numbers, smaller sorts first."""
    r = IMB_RANK[imb]
    if algo == "LOGREG":
        return (hp["C"], r, gp)
    if algo == "RF":
        return (hp["n_estimators"], hp["max_leaf_nodes"], RF_DEPTH_RANK[hp["max_depth"]],
                -hp["min_samples_leaf"], -hp["min_samples_split"], r, gp)
    if algo == "XGB":
        return (hp["n_estimators"], hp["max_depth"], r, gp)
    if algo == "MLP":
        hl = hp["hidden_layers"]
        return (sum(hl), len(hl), r, gp)
    raise ValueError(algo)


def config_index(spec):
    """config_id -> (algo, grid_position, imbalance, hyperparameters json, tie-break key)."""
    idx = {}
    for a in spec["frozen_order"]["algorithms"]:
        for c in spec["grids"][a]["configurations"]:
            idx[c["config_id"]] = (a, int(c["grid_position"]), c["imbalance"],
                                   json.dumps(c["hyperparameters"], sort_keys=True),
                                   tie_break_key(a, c["hyperparameters"], c["imbalance"], int(c["grid_position"])))
    return idx


def rederive_winner(grid_rows, algo, idx):
    """The frozen winner rule applied to persisted grid rows: min over (-score, tie_break_key, grid_position)
    taken over the WHOLE collection."""
    best = None
    for x in grid_rows:
        e = idx[x["config_id"]]
        k = (-float(x["inner_score"]), e[4], int(x["grid_position"]))
        if best is None or k < best[0]:
            best = (k, x)
    return best[1] if best else None


def pair_files(stem):
    return (f"checkpoints/{stem}.done", f"checkpoints/{stem}.json", f"models/{stem}.joblib",
            f"final_tuning_grid/{stem}_grid_results.csv")


def validate_pair(out_dir, stem, spec, require_marker=True, idx=None):
    """Re-validates one Phase A pair FROM DISK. Returns (ok, reason)."""
    out_dir = Path(out_dir)
    bpath = out_dir / "checkpoints" / f"{stem}.json"
    mpath = out_dir / "checkpoints" / f"{stem}.done"
    if not bpath.exists():
        return False, "bundle missing"
    if require_marker:
        if not mpath.exists():
            return False, "marker missing"
        try:
            if json.loads(mpath.read_text(encoding="utf-8"))["bundle_sha256"] != sha256_file(bpath):
                return False, "bundle sha256 differs from marker"
        except Exception as e:
            return False, f"marker unreadable: {e}"
    try:
        b = json.loads(bpath.read_text(encoding="utf-8"))
    except Exception as e:
        return False, f"bundle unreadable: {e}"
    ds, algo = parse_stem(stem)
    gsz = int(spec["grids"][algo]["grid_size"])
    w = b.get("winner", {})
    a9 = b.get("audit_09A", {})
    tests = [
        (b.get("stem") == stem, "stem"),
        (w.get("n_configs_evaluated") == gsz == w.get("grid_size"), "grid not walked"),
        (w.get("config_id") == f"{algo}:{w.get('grid_position', -1):05d}", "config_id"),
        (a9.get("verdict") == "PASS" and a9.get("members_match") is True and a9.get("checksum_match") is True,
         "AUDIT 09-A"),
        (b.get("classes_ok") is True, "classes_"),
        (b.get("reload_check", {}).get("pass") is True, "model reload check"),
        (len(b.get("leakage_checks", {})) > 0 and all(b["leakage_checks"].values()), "leakage"),
        (len(b.get("files", {})) == 2, "file list incomplete"),
    ]
    for ok, why in tests:
        if not ok:
            return False, why
    for rel, digest in b["files"].items():
        p = out_dir / rel
        if not p.exists() or sha256_file(p) != digest:
            return False, f"file missing or changed: {rel}"
    # the persisted grid: complete, contiguous, and its re-derived winner is the bundle's winner
    rows = read_rows(out_dir / "final_tuning_grid" / f"{stem}_grid_results.csv")
    if len(rows) != gsz or sorted(int(x["grid_position"]) for x in rows) != list(range(gsz)):
        return False, "persisted grid incomplete"
    idx = idx or config_index(spec)
    win = rederive_winner(rows, algo, idx)
    if win["config_id"] != w.get("config_id"):
        return False, f"winner not re-derivable from the persisted grid ({win['config_id']})"
    return True, "ok"


def delete_pair(out_dir, stem):
    """Removes every artefact of a pair, so it is rerun FROM THE BEGINNING."""
    out_dir = Path(out_dir)
    removed = []
    for rel in pair_files(stem):
        for p in (out_dir / rel, out_dir / (rel + ".tmp")):
            if p.exists():
                p.unlink()
                removed.append(rel)
    return removed


def failure_count(stem):
    d = LOGS / "failures"
    return len(list(d.glob(f"{stem}__attempt*.txt"))) if d.exists() else 0
