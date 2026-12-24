"""
NORMALIZED E10 PRE-TEST GATE -- SAGI_E10_EXECUTION_INSTRUCTIONS.md 6.1; EXECUTION_FROM_POOLS.md E10 (14).

Standard library only. Reads ONLY Phase A artefacts plus id lists / selected sets (E04 manifest, E05 final inner
split, E05 SMOTE plan, E07 sets). It never opens a feature row of the TEST set.

    run_gate()  -> (verdict, assertions)       writes audit/E10_PRETEST_GATE.json, and the two pre-TEST
                                               tables final_configurations.csv and audit_09A.csv

The two SEAL-STATE assertions (no test_evaluation_log.csv, no prediction file) correctly flip after the seal
is broken; the historical pre-TEST result is preserved in audit/E10_GATE_PROVENANCE.json by Phase B.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from e10_common import (AUDIT, CKPT, GRID_HEADER, LOGS, OUT, PACKAGE, PROJECT, RUN_DIR, all_pairs,  # noqa: E402
                        atomic_write_text, config_index, csv_text, load_spec, read_rows, rederive_winner,
                        sha256_file, sha_ids, sha_names, stem_of, utc_now, validate_pair, write_json)

PACKAGE_DIGESTS = {   # E10 instructions section 1 (byte digests)
    "SAGI_E11_E18_EXECUTION_INSTRUCTIONS.md": "16bc89335479bbbc97c479b96497e5e04ccbfbc59c1ab093806afc36dc053c46",
    "SAGI_H2B_EXECUTION_INSTRUCTIONS.md": "d1b20d082fbb052cce258b4b9b17e3ebe679c696ae78a605e7e6608050fb8fff",
    "docs/COMPLETE_RESEARCH_PLAN.md": "32b20e5ee506e4b365779704f12fec68fe651ba707bafc585a78ba595a4732b5",
    "docs/EXECUTION_FROM_POOLS.md": "41eaacdd1418799398156690b484fc28e588d61c864741be7c6293629eab25d3",
    "spec/e10_e18_frozen_spec.json": "0b99a8d73e6df6a9f204bd659c538bc3f6b60139e3cfbbc218ae1e05b117e610",
    "spec/validate_e10.py": "9dee0f117132584d5f233348665ae0586bfa2afa98d20187d000b93c06dbb90b",
    "spec/validate_e11_e18.py": "356dd93b7979e246b7ee94a4b325e072184aa5093379988fe359700bb324270b",
    "spec/validate_h2b.py": "51e28d1e9c35fb3736ada1f82c586bc2791612111b4a7ef5f32e1e4899cbe427",
}
E07_INPUTS = ["e04_split/SPLIT_MANIFEST.csv", "e04_split/split_player_level.csv", "e05_folds/INNER_SPLIT_FINAL.csv",
              "e05_folds/smote_neighborhood.csv", "e07_feature_sets/final_feature_sets.json",
              "e07_feature_sets/feature_set_checksums.txt"]


class Checker:
    def __init__(self, verbose):
        self.rows = []
        self.verbose = verbose

    def __call__(self, name, ok, observed, expected="", group="PRE-TEST"):
        ok = bool(ok)
        self.rows.append({"group": group, "assertion": name, "expected": str(expected), "observed": str(observed),
                          "verdict": "PASS" if ok else "FAIL"})
        if self.verbose:
            print(f"  [{'PASS' if ok else 'FAIL'}] {name} | observed: {observed}"
                  + (f" | expected: {expected}" if expected != "" else ""))
        return ok


def e07_sets():
    sets = json.loads((CKPT / "e07_feature_sets" / "final_feature_sets.json").read_text(encoding="utf-8"))
    sums = {}
    for line in (CKPT / "e07_feature_sets" / "feature_set_checksums.txt").read_text(encoding="utf-8-sig").splitlines():
        tk = line.split()
        if len(tk) == 3 and not line.lstrip().startswith("#"):
            sums[tk[0]] = (int(tk[1]), tk[2])
    return sets, sums


def run_gate(verbose=True, write=True):
    chk = Checker(verbose)
    spec = load_spec()
    ds_list = spec["frozen_order"]["datasets"]
    pairs = all_pairs(spec)
    idx = config_index(spec)

    # ---- package, documents, frozen inputs
    for rel, dg in PACKAGE_DIGESTS.items():
        p = PACKAGE / rel
        got = sha256_file(p) if p.exists() else "MISSING"
        chk(f"package digest {rel}", got == dg, got[:16], dg[:16], "PACKAGE")
    for name in ("COMPLETE_RESEARCH_PLAN.md", "EXECUTION_FROM_POOLS.md"):
        p = PROJECT / name
        got = sha256_file(p) if p.exists() else "MISSING"
        want = PACKAGE_DIGESTS[f"docs/{name}"]
        chk(f"local copy {name} replaced by the E10 package version", got == want, got[:16], want[:16], "PACKAGE")
    man = {r["path"]: r["sha256"] for r in read_rows(CKPT / "CHECKPOINT_MANIFEST.csv")}
    inputs = E07_INPUTS + [f"e02_modeling_data/modeling/{d}_{s}.csv" for d in ds_list for s in ("X", "y")]
    changed = [p for p in inputs if p not in man or sha256_file(CKPT / p) != man[p]]
    chk("E00-E07 inputs unchanged vs CHECKPOINT_MANIFEST.csv", not changed,
        f"{len(inputs) - len(changed)}/{len(inputs)} identical" + (f"; changed {changed}" if changed else ""),
        f"{len(inputs)}/{len(inputs)}", "INPUT")

    # ---- reference id sets (ids only - no TEST feature row is opened anywhere in this module)
    test, train = {}, {}
    for r in read_rows(CKPT / "e04_split" / "SPLIT_MANIFEST.csv"):
        (test if r["split"] == "TEST" else train).setdefault(r["dataset_id"], set()).add(int(r["wyscout_id"]))
    fin = {}
    for r in read_rows(CKPT / "e05_folds" / "INNER_SPLIT_FINAL.csv"):
        fin.setdefault(r["dataset_id"], {}).setdefault(r["role"], set()).add(int(r["wyscout_id"]))
    kd = {r["dataset_id"]: int(r["k_neighbors"]) for r in read_rows(CKPT / "e05_folds" / "smote_neighborhood.csv")}
    sets, sums = e07_sets()
    chk("INNER_SPLIT_FINAL covers all 16 datasets with both roles",
        len(fin) == 16 and all(set(v) == {"INNER_TRAIN", "INNER_VAL"} for v in fin.values()), len(fin), 16, "INPUT")
    chk("no TEST id in INNER_SPLIT_FINAL (any dataset, any role)",
        not any((fin[d]["INNER_TRAIN"] | fin[d]["INNER_VAL"]) & test[d] for d in ds_list),
        sum(len((fin[d]["INNER_TRAIN"] | fin[d]["INNER_VAL"]) & test[d]) for d in ds_list), 0, "INPUT")
    chk("INNER_TRAIN union INNER_VAL == manifest TRAIN, every dataset",
        all(fin[d]["INNER_TRAIN"] | fin[d]["INNER_VAL"] == train[d] for d in ds_list),
        sum(fin[d]["INNER_TRAIN"] | fin[d]["INNER_VAL"] != train[d] for d in ds_list), "0 violations", "INPUT")
    chk("E07 sets and checksums cover all 16 datasets; checksum == sha256(sorted(set))",
        len(sets) == 16 and len(sums) == 16 and all(sha_names(sets[d]) == sums[d][1] and len(sets[d]) == sums[d][0]
                                                    for d in ds_list), f"{len(sets)} sets, {len(sums)} checksums",
        16, "INPUT")

    # ---- every Phase A pair, re-validated from disk
    bundles, invalid = {}, []
    for d, a in pairs:
        stem = stem_of(d, a)
        ok, why = validate_pair(OUT, stem, spec, require_marker=True, idx=idx)
        if ok:
            bundles[(d, a)] = json.loads((OUT / "checkpoints" / f"{stem}.json").read_text(encoding="utf-8"))
        else:
            invalid.append(f"{stem}: {why}")
    chk("all 64 Phase A pairs complete: bundle + marker re-validate FROM DISK", not invalid,
        f"{len(bundles)}/64" + (f"; {invalid[:4]}" if invalid else ""), "64/64")

    # ---- COMPLETE TUNING-GRID PERSISTENCE (hard)
    total, bad_grid, bad_dec, bad_cols, red = 0, [], [], [], 0
    grids = {}
    for d, a in pairs:
        stem = stem_of(d, a)
        gp = OUT / "final_tuning_grid" / f"{stem}_grid_results.csv"
        if not gp.exists():
            bad_grid.append(f"{stem} MISSING")
            continue
        with open(gp, encoding="utf-8-sig", newline="") as fh:
            header = fh.readline().strip().split(",")
        rows = read_rows(gp)
        grids[(d, a)] = rows
        total += len(rows)
        gsz = int(spec["grids"][a]["grid_size"])
        if header != GRID_HEADER:
            bad_cols.append(stem)
        if len(rows) != gsz or sorted(int(x["grid_position"]) for x in rows) != list(range(gsz)):
            bad_grid.append(f"{stem} rows {len(rows)}/{gsz}")
            continue
        for x in rows:
            e = idx.get(x["config_id"])
            try:
                hp_ok = e is not None and json.dumps(json.loads(x["hyperparameters"]), sort_keys=True) == e[3]
                s = float(x["inner_score"])
            except Exception:
                hp_ok, s = False, float("nan")
            if (not hp_ok or e[0] != a or e[1] != int(x["grid_position"]) or e[2] != x["imbalance"]
                    or x["dataset_id"] != d or x["algorithm"] != a or not (0.0 <= s <= 1.0)):
                bad_dec.append(f"{stem} {x['config_id']}")
                break
        b = bundles.get((d, a))
        if b and rederive_winner(rows, a, idx)["config_id"] == b["winner"]["config_id"]:
            red += 1
    chk("tuning-grid persistence: 64 files, row count == grid_size, positions 0..n-1, no gap / duplicate",
        not bad_grid and len(grids) == 64, f"{len(grids)} files; {len(bad_grid)} violations {bad_grid[:3]}",
        "64 complete")
    chk("every grid file carries the frozen columns (config_id, imbalance, hyperparameters, inner score)",
        not bad_cols and len(grids) == 64, f"{len(bad_cols)} violations", 0)
    chk("every persisted row decodes to the frozen configuration; every inner score finite in [0,1]",
        not bad_dec, f"{len(bad_dec)} violations {bad_dec[:3]}", 0)
    chk("total persisted final-tuning evaluations == 32,000", total == 32000, f"{total:,}", "32,000")
    chk("ALL 64 winners re-derived from the persisted grids by min(-score, tie_break_key, grid_position)",
        red == 64, f"{red}/64", "64/64")

    # ---- AUDIT 09-A (hard), recomputed here independently of the bundle's own verdict
    a9_rows, mm, cm = [], 0, 0
    for d, a in pairs:
        b = bundles.get((d, a))
        if not b:
            continue
        sel = b["feature_set"]
        members = list(sel) == list(sets[d])
        csum = sha_names(sel) == sums[d][1]
        mm += members
        cm += csum
        a9_rows.append([d, a, len(sel), len(sets[d]), members, csum, sha_names(sel), sums[d][1],
                        "PASS" if members and csum else "FAIL"])
    chk("AUDIT 09-A members_match (same members, SAME ORDER) for all 64", mm == 64, f"{mm}/64", "64/64")
    chk("AUDIT 09-A checksum_match sha256(sorted(selected_)) == E07 checksum for all 64", cm == 64, f"{cm}/64",
        "64/64")

    # ---- the final inner split used == INNER_SPLIT_FINAL exactly; no TEST id reachable
    split_bad, test_bad = [], []
    for (d, a), b in bundles.items():
        i = b["ids"]
        if (i["sha_inner_train"] != sha_ids(fin[d]["INNER_TRAIN"]) or i["sha_inner_val"] != sha_ids(fin[d]["INNER_VAL"])
                or i["n_inner_train"] != len(fin[d]["INNER_TRAIN"]) or i["n_inner_val"] != len(fin[d]["INNER_VAL"])):
            split_bad.append(stem_of(d, a))
        if (i["sha_train"] != sha_ids(train[d]) or i["n_train"] != len(train[d]) or not all(b["leakage_checks"].values())
                or b.get("test_guard_checks", 0) <= 0):
            test_bad.append(stem_of(d, a))
    chk("the final inner split used equals INNER_SPLIT_FINAL.csv exactly, all 16 datasets x 4 algorithms",
        not split_bad and len(bundles) == 64, f"{len(split_bad)} violations {split_bad[:3]}", 0)
    chk("no TEST id reachable from any Phase A artefact (fit rows == manifest TRAIN; guard active; leakage checks)",
        not test_bad and len(bundles) == 64, f"{len(test_bad)} violations {test_bad[:3]}", 0)
    id_cols = [p.name for p in list((OUT / "final_tuning_grid").glob("*.csv"))
               if "wyscout_id" in p.read_text(encoding="utf-8").splitlines()[0]] if (OUT / "final_tuning_grid").exists() else []
    chk("no Phase A grid file carries a player id column", not id_cols, len(id_cols), 0)

    # ---- estimators
    cls_bad = [stem_of(d, a) for (d, a), b in bundles.items()
               if not (b["classes_ok"] and b["classes_pipeline"] == [0, 1, 2] and b["classes_estimator"] == [0, 1, 2])]
    chk("every final estimator reports classes_ == [0, 1, 2]", not cls_bad and len(bundles) == 64,
        f"{64 - len(cls_bad) if len(bundles) == 64 else len(bundles) - len(cls_bad)}/64", "64/64")
    rl_bad = [stem_of(d, a) for (d, a), b in bundles.items() if not b["reload_check"]["pass"]]
    chk("every persisted pipeline reloads faithfully (bit-identical; RF <= 1e-12 + identical labels)",
        not rl_bad and len(bundles) == 64, f"{len(rl_bad)} failures {rl_bad[:3]}", 0)
    kd_bad = [stem_of(d, a) for (d, a), b in bundles.items() if b["winner"]["smote_k_neighbors"] != kd[d]]
    chk("k_D used == e05_folds/smote_neighborhood.csv for every pair", not kd_bad, f"{len(kd_bad)} violations", 0)

    # ---- hygiene
    left = [p.name for p in OUT.rglob("*.tmp")] + [p.name for p in OUT.rglob("*.lock")] if OUT.exists() else []
    chk("no leftover .tmp / .lock files", not left, left[:4] or 0, 0)

    # ---- seal state (these two flip after the seal is broken - by design)
    pred_dir = OUT / "predictions"
    n_pred = len(list(pred_dir.glob("*.csv"))) if pred_dir.exists() else 0
    chk("SEAL STATE: test_evaluation_log.csv does not exist yet", not (OUT / "test_evaluation_log.csv").exists(),
        "absent" if not (OUT / "test_evaluation_log.csv").exists() else "PRESENT", "absent", "SEAL")
    chk("SEAL STATE: no TEST prediction file exists yet", n_pred == 0, n_pred, 0, "SEAL")

    n_fail = sum(r["verdict"] == "FAIL" for r in chk.rows)
    verdict = "PASS" if n_fail == 0 else "FAIL"

    if write:
        # the two pre-TEST tables (derived from the re-validated bundles only)
        if len(bundles) == 64:
            fc = []
            for d, a in pairs:
                w = bundles[(d, a)]["winner"]
                fc.append([d, a, w["config_id"], w["grid_position"], w["imbalance"], w["hyperparameters"],
                           repr(w["inner_score"]), w["n_tied_at_top"], w["tie_break_applied"], w["n_selected"],
                           w["feature_set_sha"]])
            atomic_write_text(OUT / "final_configurations.csv", csv_text(
                ["dataset_id", "algorithm", "config_id", "grid_position", "imbalance", "hyperparameters",
                 "inner_score", "n_tied_at_top", "tie_break_applied", "n_selected", "feature_set_sha"], fc))
            atomic_write_text(OUT / "audit_09A.csv", csv_text(
                ["dataset_id", "algorithm", "n_selected_final", "n_selected_e07", "members_match", "checksum_match",
                 "final_sha256", "e07_sha256", "verdict"], a9_rows))
        write_json(AUDIT / "E10_PRETEST_GATE.json", {
            "utc": utc_now(), "verdict": verdict, "n_assertions": len(chk.rows), "n_failures": n_fail,
            "note": "regenerated on every run; the two SEAL assertions flip to FAIL once TEST has been evaluated - "
                    "the historical pre-TEST result is preserved in E10_GATE_PROVENANCE.json",
            "assertions": chk.rows})
        lines = ["E10 PRE-TEST GATE  (verdict | assertion | observed | expected)"]
        lines += [f"[{r['verdict']}] {r['assertion']} | observed: {r['observed']}"
                  + (f" | expected: {r['expected']}" if r["expected"] else "") for r in chk.rows]
        lines.append(f"E10 PRE-TEST GATE: {len(chk.rows) - n_fail} PASS, {n_fail} FAIL -> {verdict}")
        atomic_write_text(RUN_DIR / "logs" / "E10_pretest_gate.log", "\n".join(lines) + "\n")
    return verdict, chk.rows


if __name__ == "__main__":
    v, rows = run_gate()
    print(f"\nE10 PRE-TEST GATE: {v} ({len(rows)} assertions, {sum(r['verdict'] == 'FAIL' for r in rows)} failures)")
    sys.exit(0 if v == "PASS" else 1)
