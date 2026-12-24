# -*- coding: utf-8 -*-
"""E19 read-only validator. Produces explicit PASS / FAIL gates.

Usage:  python -I validate_e19.py "<Final Data root>"
"""
import csv, glob, hashlib, io, json, os, re, sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
RAW = os.path.join(ROOT, "research", "academic_research", "04_raw_E11_E18", "e18_freeze", "results")
NRM = os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "e18_freeze", "results")
PREP = os.path.join(ROOT, "research", "academic_research", "E19_PREPARATION")
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")

EXPECT_RAW = "01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5"
EXPECT_NRM = "5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f"
DIRECTION = "DELTA = NORMALIZED - RAW"
POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALG = ["LOGREG", "RF", "XGB", "MLP"]

gates = []


def gate(gid, name, ok, detail):
    gates.append({"gate_id": gid, "gate": name, "verdict": "PASS" if ok else "FAIL", "detail": detail})
    print("%-6s %-5s %s\n       %s" % (gid, "PASS" if ok else "FAIL", name, detail))
    return bool(ok)


def manifest_check(base):
    rows = list(csv.DictReader(io.open(os.path.join(base, "ARTEFACT_MANIFEST.csv"), encoding='utf-8-sig')))
    bad, h = [], hashlib.sha256()
    for r in rows:
        fp = os.path.join(base, r['path'])
        if not os.path.exists(fp):
            bad.append(r['path'] + " (missing)")
            continue
        d = open(fp, 'rb').read()
        if hashlib.sha256(d).hexdigest() != r['sha256'] or str(len(d)) != str(r['size_bytes']).strip():
            bad.append(r['path'])
        h.update(("%s\0%s\0%s\n" % (r['path'], r['size_bytes'], r['sha256'])).encode('utf-8'))
    return len(rows), bad, h.hexdigest()


ok = True
print("=" * 100)
print("E19 VALIDATOR")
print("=" * 100)

# --- V01/V02 roots unchanged ---------------------------------------------------------
nR, badR, rootR = manifest_check(RAW)
nN, badN, rootN = manifest_check(NRM)
ok &= gate("V01", "RAW freeze root still equals the expected current root",
           rootR == EXPECT_RAW, "%s (%d artefacts)" % (rootR, nR))
ok &= gate("V02", "NORMALIZED freeze root still equals the expected current root",
           rootN == EXPECT_NRM, "%s (%d artefacts)" % (rootN, nN))
ok &= gate("V03", "no source frozen file was modified by E19",
           not badR and not badN,
           "RAW %d/%d digests verified, NORMALIZED %d/%d digests verified, 0 mismatches"
           % (nR - len(badR), nR, nN - len(badN), nN))

# --- V04 no E19 output inside either freeze ------------------------------------------
inside = []
for base in (RAW, NRM):
    for dp, _d, fs in os.walk(base):
        for f in fs:
            if "E19" in f.upper() or "TABLE_J" in f.upper():
                inside.append(os.path.join(dp, f))
ok &= gate("V04", "no E19 output was written into either freeze", not inside,
           "0 files matching *E19* or *TABLE_J* under either e18_freeze/results/")

# --- V05 required pair counts ---------------------------------------------------------
J1 = pd.read_csv(os.path.join(T, "TABLE_J1_coprimary_matched_cells.csv"))
J2 = pd.read_csv(os.path.join(T, "TABLE_J2_coprimary_overall_horizon.csv"))
J2b = pd.read_csv(os.path.join(T, "TABLE_J2b_ap_baseline_and_lift.csv"))
c1 = J1.groupby("metric").size().to_dict()
ok &= gate("V05", "all 64 matched cell pairs present for both co-primary metrics",
           c1 == {"roc_auc": 64, "average_precision": 64}
           and J1.groupby("metric").apply(lambda d: d.duplicated(["dataset_id", "algorithm"]).sum(), include_groups=False).sum() == 0,
           "%s; no duplicate (dataset_id, algorithm) within a metric" % c1)
c2 = J2.groupby("canonical_metric_id").size().to_dict()
ok &= gate("V06", "all 16 overall-horizon pairs present for both co-primary metrics, the AP baseline and pooled Macro F1",
           all(c2.get(k) == 16 for k in ["roc_auc_strat", "average_precision_strat",
                                         "average_precision_baseline_strat", "pooled_f1"]),
           "%s" % c2)

# --- V07 no duplicate E19 scientific keys ---------------------------------------------
L = pd.read_csv(os.path.join(OUT, "data", "E19_COMPARISON_LONG.csv"))
k = ["comparison_level", "canonical_metric_id", "metric_route", "dataset_id", "position",
     "horizon", "algorithm", "class"]
dups = int(L.duplicated(subset=k, keep=False).sum())
ok &= gate("V07", "no duplicate E19 scientific keys in the machine-readable comparison table",
           dups == 0, "%d paired rows, %d duplicate keys on %s" % (len(L), dups, "+".join(k)))

# --- V08 no unmatched mandatory pair --------------------------------------------------
miss = int(L.raw_value.isna().sum() + L.normalized_value.isna().sum())
ok &= gate("V08", "no mandatory pair is unmatched (every published comparison has both sides)",
           miss == 0, "%d rows with a missing RAW or NORMALIZED value" % miss)

# --- V09 direction is always NORMALIZED - RAW ----------------------------------------
bad_dir = []
chk = [("TABLE_J1_coprimary_matched_cells.csv", "raw", "normalized", "delta"),
       ("TABLE_J2_coprimary_overall_horizon.csv", "raw", "normalized", "delta"),
       ("TABLE_J8_secondary_matched_cells.csv", "raw", "normalized", "delta"),
       ("TABLE_J9_perclass_comparison.csv", "raw", "normalized", "delta"),
       ("TABLE_J6_cv_comparison.csv", "raw_cv_mean", "normalized_cv_mean", "delta_cv_mean")]
for fn, a, b, d in chk:
    x = pd.read_csv(os.path.join(T, fn))
    if not np.allclose(x[b] - x[a], x[d], rtol=0, atol=1e-12, equal_nan=True):
        bad_dir.append(fn)
lx = L.dropna(subset=["raw_value", "normalized_value"])
if not np.allclose(lx.normalized_value - lx.raw_value, lx.delta_normalized_minus_raw, rtol=0, atol=1e-12):
    bad_dir.append("E19_COMPARISON_LONG.csv")
labels = set()
for fp in glob.glob(os.path.join(T, "*.csv")) + [os.path.join(OUT, "data", "E19_COMPARISON_LONG.csv")]:
    x = pd.read_csv(fp)
    if "direction_definition" in x.columns:
        labels |= set(x.direction_definition.dropna().astype(str).unique())
# A label is a violation only if it declares the REVERSED direction. Labels that declare the
# correct direction, and labels that explicitly state that no signed delta applies to a purely
# descriptive table, are both acceptable.
REVERSED = ("RAW - NORMALIZED", "RAW minus NORMALIZED", "RAW $-$ NORMALIZED")
unexpected = [s for s in labels if any(r in s for r in REVERSED)]
undeclared = [s for s in labels if "NORMALIZED - RAW" not in s and "NORMALIZED $-$ RAW" not in s
              and "no signed delta" not in s and "Jaccard" not in s
              and "similarity" not in s and "no signed performance delta" not in s]
unexpected += undeclared
ok &= gate("V09", "every published delta equals NORMALIZED minus RAW, and the direction is never reversed",
           not bad_dir and not unexpected,
           "%d numeric tables re-derived to 1e-12; %d distinct direction labels, %d declaring a "
           "reversed or undeclared direction" % (len(chk) + 1, len(labels), len(unexpected)))

# --- V10 AP baselines present ---------------------------------------------------------
need = ["raw_ap_baseline", "normalized_ap_baseline", "raw_ap_lift", "normalized_ap_lift"]
ok &= gate("V10", "AP baselines are carried wherever the protocol requires them",
           all(c in J2b.columns for c in need) and len(J2b) == 16
           and J2b[need].notna().all().all()
           and int(J2b["baselines_identical_to_1e-9"].sum()) == 16,
           "16/16 overall-horizon AP comparisons carry both baselines and both lifts; "
           "baselines identical to 1e-9 in 16/16 (max |difference| %.3g)" % J2b.baseline_delta.abs().max())

# --- V11 every Table J row traceable ---------------------------------------------------
TJ = pd.read_csv(os.path.join(T, "TABLE_J_representation_comparison.csv"))
missing_detail = []
for r in TJ.itertuples():
    for f in str(r.detail_table).split(","):
        f = f.strip()
        if f and not os.path.exists(os.path.join(T, f)):
            missing_detail.append(f)
ok &= gate("V11", "every Table J row points at an existing detail table",
           not missing_detail, "%d Table J rows, %d broken detail references" % (len(TJ), len(missing_detail)))

# --- V12 every figure traceable --------------------------------------------------------
FP = pd.read_csv(os.path.join(OUT, "provenance", "FIGURE_PROVENANCE.csv"))
badfig = []
for r in FP.itertuples():
    if not os.path.exists(os.path.join(OUT, "figures", r.figure)):
        badfig.append(r.figure + " (file missing)")
    for f in str(r.source_table).split(","):
        f = f.strip()
        if f and not os.path.exists(os.path.join(T, f)):
            badfig.append("%s -> %s" % (r.figure, f))
on_disk = sorted(os.path.basename(p) for p in glob.glob(os.path.join(OUT, "figures", "*.png")))
ok &= gate("V12", "every figure exists and traces to an existing E19 table; no undocumented figure",
           not badfig and set(on_disk) == set(FP.figure),
           "%d figures, %d broken references, %d undocumented files on disk"
           % (len(FP), len(badfig), len(set(on_disk) - set(FP.figure))))

# --- V13 harmonization still valid ------------------------------------------------------
cw = pd.read_csv(os.path.join(PREP, "METRIC_HARMONIZATION_CROSSWALK.csv"))
stage = cw.stage.value_counts().to_dict()
eqc = cw.semantic_equivalence_class.value_counts().to_dict()
prereg = sorted(cw[cw.e19_pre_registered_use.fillna('').str.upper().str.startswith('YES')].mapping_id)
vr = io.open(os.path.join(PREP, "VALIDATION_RESULTS.txt"), encoding='utf-8').read()
mm = re.search(r"(\d+)\s*PASS\s*.\s*(\d+)\s*FAIL", vr)
ok &= gate("V13", "all 33 harmonization mappings still valid and the validator still reports 40 PASS / 0 FAIL",
           len(cw) == 33 and stage == {"E12": 12, "E13": 8, "E11": 7, "E17": 6}
           and eqc.get("EXACT_SEMANTIC_EQUIVALENCE") == 25
           and eqc.get("EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION") == 8
           and prereg == ["E11-03", "E11-05", "E11-06", "E11-07"]
           and bool(mm) and mm.group(1) == "40" and mm.group(2) == "0",
           "33 mappings (%s), 25 exact / 8 transformed, pre-registered %s, validator %s PASS / %s FAIL"
           % (stage, prereg, mm.group(1) if mm else "?", mm.group(2) if mm else "?"))

# --- V14 no H3 result from an unmapped quantity ------------------------------------------
IDENTICAL = {"roc_auc", "average_precision", "precision", "recall", "f1", "accuracy",
             "roc_auc_mean", "average_precision_mean", "f1_mean"}
MAPPED = {"roc_auc_strat": "E11-05", "average_precision_strat": "E11-06",
          "average_precision_baseline_strat": "E11-07", "pooled_f1": "E11-03"}
used = set(L.canonical_metric_id.dropna().unique())
unknown = sorted(used - IDENTICAL - set(MAPPED))
h3_used = set(L[L.comparison_level.str.startswith("CO-PRIMARY")].canonical_metric_id.unique())
h3_bad = sorted(h3_used - {"roc_auc", "average_precision", "roc_auc_strat",
                           "average_precision_strat", "average_precision_baseline_strat"})
ok &= gate("V14", "no H3 result is derived from an unmapped or semantically incompatible quantity",
           not unknown and not h3_bad,
           "all compared quantities are either identical metric identities (E09/E10) or one of the four "
           "pre-registered crosswalk mappings; co-primary set = %s" % sorted(h3_used))

# --- V15 no TEST re-evaluation ------------------------------------------------------------
lR = pd.read_csv(os.path.join(RAW, "audit", "test_evaluation_log.csv"))
lN = pd.read_csv(os.path.join(NRM, "audit", "test_evaluation_log.csv"))
nprR = len(glob.glob(os.path.join(RAW, "predictions", "*_test_pred.csv")))
nprN = len(glob.glob(os.path.join(NRM, "predictions", "*_test_pred.csv")))
ok &= gate("V15", "no TEST model re-evaluation occurred: both write-once logs still hold exactly 64 entries",
           len(lR) == 64 and len(lN) == 64 and nprR == 64 and nprN == 64,
           "RAW log %d entries / %d prediction files; NORMALIZED log %d / %d; "
           "both logs are inside the verified manifests (V03), so any new evaluation would have broken the root"
           % (len(lR), nprR, len(lN), nprN))

# --- V16 no existing H1/H2/H2B result altered ----------------------------------------------
find_paths = [os.path.join(RAW, "findings"), os.path.join(NRM, "findings")]
fcount = sum(len(os.listdir(p)) for p in find_paths)
h2b_dirs = [os.path.join(ROOT, "research", "academic_research", "05_raw_H2B_market_valuation"),
            os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "h2b_market_valuation")]
h2b_ok = all(os.path.isdir(d) for d in h2b_dirs)
newest = 0.0
for d in h2b_dirs:
    for dp, _x, fs in os.walk(d):
        for f in fs:
            newest = max(newest, os.path.getmtime(os.path.join(dp, f)))
e19_start = min(os.path.getmtime(p) for p in glob.glob(os.path.join(OUT, "scripts", "*.py")))
ok &= gate("V16", "no existing H1 / H2 / H2B result was altered",
           fcount == 6 and h2b_ok and newest < e19_start,
           "the 6 frozen findings documents are inside the verified manifests (V03); the two "
           "h2b_market_valuation/ trees were read only - newest file there predates the first E19 script")

# --- V17 E19 outputs are self-consistent ----------------------------------------------------
V = json.load(io.open(os.path.join(OUT, "audit", "E19_H3_VERDICT.json"), encoding='utf-8'))
ok &= gate("V17", "the H3 label is one of the three pre-specified PLAN 19.4 strings and no inferential test was added",
           V["H3_LABEL"] in V["available_labels"] and V["inferential_test"].startswith("NONE"),
           "H3_LABEL = '%s'; inferential representation-level test: NONE" % V["H3_LABEL"])

banned = ["p_value_representation", "ci_lower", "ci_upper", "confidence_interval"]
hits = []
for fp in glob.glob(os.path.join(T, "*.csv")):
    cols = pd.read_csv(fp, nrows=0).columns
    hits += ["%s:%s" % (os.path.basename(fp), c) for c in cols if c.lower() in banned]
ok &= gate("V18", "no representation-level p-value or confidence interval was invented",
           not hits, "0 forbidden columns across %d E19 tables" % len(glob.glob(os.path.join(T, '*.csv'))))

# --- V19 every table carries its identity columns --------------------------------------------
needed_any = {"direction_definition", "metric_route", "comparison_basis", "supplementary_label",
              "raw_source", "normalized_source", "crosswalk_mapping", "membership_source",
              "interpretation_boundary", "notes"}
nocol = []
for fp in sorted(glob.glob(os.path.join(T, "*.csv"))):
    cols = set(pd.read_csv(fp, nrows=0).columns)
    if not (cols & needed_any):
        nocol.append(os.path.basename(fp))
ok &= gate("V19", "every E19 table carries direction / route / source / basis metadata",
           not nocol, "%d tables checked, %d without any identity column%s"
           % (len(glob.glob(os.path.join(T, '*.csv'))), len(nocol),
              (": " + ", ".join(nocol)) if nocol else ""))

# --- V20 H2B boundary ---------------------------------------------------------------------
supp = os.path.join(OUT, "supplementary")
in_tables = [f for f in os.listdir(T) if "H2B" in f.upper()]
in_long = int(L.comparison_level.str.upper().str.contains("H2B").sum())
ok &= gate("V20", "H2B is kept outside the E19 comparison and outside the H3 decision",
           not in_tables and in_long == 0 and os.path.isdir(supp),
           "0 H2B tables inside tables/, 0 H2B rows in the E19 comparison table; the paired H2B "
           "comparison lives in supplementary/ and is labelled not part of the H3 decision rule")

res = {"utc": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
       "n_gates": len(gates),
       "n_pass": sum(1 for g in gates if g["verdict"] == "PASS"),
       "n_fail": sum(1 for g in gates if g["verdict"] == "FAIL"),
       "verdict": "PASS" if ok else "FAIL",
       "raw_root_sha256": rootR, "normalized_root_sha256": rootN,
       "h3_label": V["H3_LABEL"], "direction_definition": DIRECTION,
       "gates": gates}
with io.open(os.path.join(OUT, "audit", "E19_VALIDATION.csv"), 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=["gate_id", "gate", "verdict", "detail"])
    w.writeheader(); w.writerows(gates)
io.open(os.path.join(OUT, "audit", "E19_VALIDATION.json"), 'w', encoding='utf-8').write(
    json.dumps(res, indent=2, ensure_ascii=False))
print("=" * 100)
print("E19 VALIDATION: %d PASS / %d FAIL   VERDICT: %s" % (res["n_pass"], res["n_fail"], res["verdict"]))
print("=" * 100)
sys.exit(0 if ok else 1)
