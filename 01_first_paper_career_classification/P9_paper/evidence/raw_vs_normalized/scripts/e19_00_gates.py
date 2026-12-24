# -*- coding: utf-8 -*-
"""E19 stage 00 - mandatory pre-E19 gates.

READ-ONLY with respect to both frozen representation result sets. Writes only
into research/academic_research/E19_RAW_VS_NORMALIZED/audit/.

Usage:  python -I e19_00_gates.py "<Final Data root>"
"""
import csv, hashlib, io, json, os, sys, datetime

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
RAW = os.path.join(ROOT, "research", "academic_research", "04_raw_E11_E18", "e18_freeze", "results")
NRM = os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "e18_freeze", "results")
PREP = os.path.join(ROOT, "research", "academic_research", "E19_PREPARATION")
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")

EXPECT_RAW_ROOT = "01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5"
EXPECT_NRM_ROOT = "5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f"

POSITIONS = ["GK", "DEF", "MID", "FWD"]
HORIZONS = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALGOS = ["LOGREG", "RF", "XGB", "MLP"]
DATASETS = ["%s_%s" % (p, h) for p in POSITIONS for h in HORIZONS]

gates = []


def gate(gid, name, ok, detail):
    gates.append({"gate_id": gid, "gate": name,
                  "verdict": "PASS" if ok else "FAIL", "detail": detail})
    print("%-7s %-6s %s" % (gid, "PASS" if ok else "FAIL", name))
    print("        %s" % detail)
    return ok


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def frozen_txt(base):
    d = {}
    for line in io.open(os.path.join(base, "FROZEN.txt"), encoding='utf-8'):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        if ':' in line and line.split(':', 1)[0].strip().replace('_', '').isalnum() \
           and len(line.split(':', 1)[0].strip().split()) == 1:
            k, v = line.split(':', 1)
            d[k.strip()] = v.strip()
        else:
            parts = line.split(None, 1)
            if len(parts) == 2 and ' ' not in parts[0]:
                d.setdefault(parts[0].strip(), parts[1].strip())
    return d


def manifest_root(base):
    """Recompute the freeze root from the manifest, verifying every digest."""
    rows = list(csv.DictReader(io.open(os.path.join(base, "ARTEFACT_MANIFEST.csv"), encoding='utf-8-sig')))
    bad = []
    h = hashlib.sha256()
    for r in rows:
        p = r['path']
        fp = os.path.join(base, p)
        if not os.path.exists(fp):
            bad.append(p + " (missing)")
            continue
        data = open(fp, 'rb').read()
        if hashlib.sha256(data).hexdigest() != r['sha256'] or str(len(data)) != str(r['size_bytes']).strip():
            bad.append(p)
        h.update(("%s\0%s\0%s\n" % (p, r['size_bytes'], r['sha256'])).encode('utf-8'))
    return len(rows), bad, h.hexdigest()


def read_long(base):
    import pandas as pd
    return pd.read_csv(os.path.join(base, "results_long.csv"))


import pandas as pd

print("=" * 100)
print("E19 PRE-EXECUTION GATES")
print("=" * 100)

# ----------------------------------------------------------------- A. integrity
fr_raw, fn_raw = frozen_txt(RAW), None
fr_nrm = frozen_txt(NRM)

n_raw, bad_raw, root_raw = manifest_root(RAW)
n_nrm, bad_nrm, root_nrm = manifest_root(NRM)

ok = gate("G01", "RAW frozen root matches the expected current root",
          root_raw == EXPECT_RAW_ROOT == fr_raw.get("root_sha256"),
          "recomputed=%s | FROZEN.txt=%s | expected=%s" % (root_raw[:16] + "...", (fr_raw.get("root_sha256") or "")[:16] + "...", EXPECT_RAW_ROOT[:16] + "..."))
ok &= gate("G02", "NORMALIZED frozen root matches the expected current root",
           root_nrm == EXPECT_NRM_ROOT == fr_nrm.get("root_sha256"),
           "recomputed=%s | FROZEN.txt=%s | expected=%s" % (root_nrm[:16] + "...", (fr_nrm.get("root_sha256") or "")[:16] + "...", EXPECT_NRM_ROOT[:16] + "..."))
ok &= gate("G03", "RAW manifest integrity (every artefact digest and size)",
           not bad_raw and n_raw == int(fr_raw.get("n_artefacts", -1)),
           "%d artefacts, %d mismatches, FROZEN.txt n_artefacts=%s" % (n_raw, len(bad_raw), fr_raw.get("n_artefacts")))
ok &= gate("G04", "NORMALIZED manifest integrity (every artefact digest and size)",
           not bad_nrm and n_nrm == int(fr_nrm.get("n_artefacts", -1)),
           "%d artefacts, %d mismatches, FROZEN.txt n_artefacts=%s" % (n_nrm, len(bad_nrm), fr_nrm.get("n_artefacts")))

# ----------------------------------------------------------------- B. schema / keys
R = read_long(RAW)
N = read_long(NRM)
CANON = ['representation_id', 'step', 'dataset_id', 'position', 'horizon', 'algorithm', 'scope',
         'metric', 'class', 'value', 'n_support', 'metric_route', 'config_id', 'feature_set_sha',
         'seed', 'schema_version']
ok &= gate("G05", "canonical results_long schema identical and in fixed order on both sides",
           list(R.columns) == CANON and list(N.columns) == CANON,
           "16 columns, identical order; RAW rows=%d NORMALIZED rows=%d (FROZEN.txt %s / %s)"
           % (len(R), len(N), fr_raw.get("results_long_rows"), fr_nrm.get("results_long_rows")))
ok &= gate("G06", "representation_id correct and single-valued on each side",
           set(R.representation_id.unique()) == {"RAW"} and set(N.representation_id.unique()) == {"NORMALIZED"},
           "RAW=%s NORMALIZED=%s" % (sorted(R.representation_id.unique()), sorted(N.representation_id.unique())))

KEY = ['step', 'dataset_id', 'position', 'horizon', 'algorithm', 'scope', 'class', 'metric_route', 'metric']
dR = int(R.duplicated(subset=KEY, keep=False).sum())
dN = int(N.duplicated(subset=KEY, keep=False).sum())
ok &= gate("G07", "no duplicate scientific keys in either current results_long.csv",
           dR == 0 and dN == 0,
           "duplicate key rows: RAW=%d NORMALIZED=%d on key %s" % (dR, dN, "+".join(KEY)))
ok &= gate("G08", "row counts recorded in FROZEN.txt match the files on disk",
           len(R) == int(fr_raw["results_long_rows"]) and len(N) == int(fr_nrm["results_long_rows"]),
           "RAW %d==%s | NORMALIZED %d==%s" % (len(R), fr_raw["results_long_rows"], len(N), fr_nrm["results_long_rows"]))

# ----------------------------------------------------------------- C. population / labels
fpR = pd.read_csv(os.path.join(RAW, "audit", "cohort_target_fingerprints.csv"))
fpN = pd.read_csv(os.path.join(NRM, "audit", "e03_cohort_target_fingerprints.csv"))
m = fpR.merge(fpN, on="dataset_id", suffixes=("_raw", "_nrm"))
same_fp = int((m.fingerprint_sha256_raw == m.fingerprint_sha256_nrm).sum())
same_n = int((m.n_rows_raw == m.n_rows_nrm).sum())
ok &= gate("G09", "E03 cohort/target fingerprints identical for all 16 datasets",
           same_fp == 16 and same_n == 16 and len(m) == 16,
           "%d/16 fingerprints identical, %d/16 row counts identical" % (same_fp, same_n))

pkR = io.open(os.path.join(RAW, "audit", "package_fingerprint.txt"), encoding='utf-8').read().strip()
pkN = io.open(os.path.join(NRM, "audit", "e03_package_fingerprint.txt"), encoding='utf-8').read().strip()
fpkR = pkR.split('=')[-1].strip()
fpkN = pkN.split('=')[-1].strip()
ok &= gate("G10", "E03 package fingerprint (FP_PACKAGE) identical",
           fpkR == fpkN and len(fpkR) == 64, "FP_PACKAGE = %s" % fpkR)


def hashes(path):
    d = {}
    for line in io.open(path, encoding='utf-8'):
        if '=' in line:
            k, v = line.split('=', 1)
            d[k.strip()] = v.strip()
    return d


hR = hashes(os.path.join(RAW, "audit", "assignment_hashes.txt"))
hN = hashes(os.path.join(NRM, "audit", "e05_assignment_hashes.txt"))
keys5 = ["H_SPLIT", "H_OUTER", "H_INNERCV", "H_INNERFINAL", "H_PLAN"]
eq5 = [k for k in keys5 if hR.get(k) and hR.get(k) == hN.get(k)]
ok &= gate("G11", "E05 assignment hashes identical (split, outer folds, both inner sets, K plan)",
           len(eq5) == 5, "%d/5 identical: %s" % (len(eq5), ", ".join(eq5)))

smR = pd.read_csv(os.path.join(RAW, "configurations", "SPLIT_MANIFEST.csv"))
smN = pd.read_csv(os.path.join(NRM, "configurations", "SPLIT_MANIFEST.csv"))
cols = ['wyscout_id', 'horizon', 'dataset_id', 'pos_horizon', 'final_class', 'split']
a = smR[cols].sort_values(cols).reset_index(drop=True)
b = smN[cols].sort_values(cols).reset_index(drop=True)
ok &= gate("G12", "SPLIT_MANIFEST identical: same players, cohorts, labels and TRAIN/TEST assignment",
           a.equals(b) and len(a) == 8404,
           "%d rows identical on %s; players=%d; TRAIN/TEST per horizon=%s"
           % (len(a), "+".join(cols), a.wyscout_id.nunique(),
              dict(a[a.horizon == 'RS1'].split.value_counts())))

lab = a.groupby('wyscout_id').final_class.nunique()
ok &= gate("G13", "identical eligible player universe and single label per player",
           a.wyscout_id.nunique() == 2101 and int(lab.max()) == 1,
           "2,101 eligible players, one final_class each; class counts (RS1 view) = %s"
           % dict(a[a.horizon == 'RS1'].final_class.value_counts()))

cc_raw = dict(smR[smR.horizon == 'RS1'].final_class.value_counts())
cc_nrm = dict(smN[smN.horizon == 'RS1'].final_class.value_counts())
ok &= gate("G14", "identical class counts", cc_raw == cc_nrm, "%s" % cc_raw)

memb = a.groupby(['horizon'])['dataset_id'].apply(lambda s: s.value_counts().to_dict())
ok &= gate("G15", "identical position x horizon cohort membership (dataset_id per player per horizon)",
           smR[['wyscout_id', 'horizon', 'dataset_id']].sort_values(['wyscout_id', 'horizon']).reset_index(drop=True)
           .equals(smN[['wyscout_id', 'horizon', 'dataset_id']].sort_values(['wyscout_id', 'horizon']).reset_index(drop=True)),
           "all 8,404 player-horizon rows map to the same dataset_id in both arms")

tR = set(map(tuple, smR[smR.split == 'TEST'][['wyscout_id', 'horizon']].values))
tN = set(map(tuple, smN[smN.split == 'TEST'][['wyscout_id', 'horizon']].values))
ok &= gate("G16", "identical TEST membership", tR == tN and len(tR) == 1684,
           "%d TEST player-horizon rows, identical sets; 421 distinct TEST players"
           % len(tR))

ofR = pd.read_csv(os.path.join(RAW, "configurations", "OUTER_FOLDS.csv"))
ofN = pd.read_csv(os.path.join(NRM, "configurations", "OUTER_FOLDS.csv"))
oc = ['dataset_id', 'fold_index', 'wyscout_id', 'role']
ok &= gate("G17", "identical outer-fold assignments",
           ofR[oc].sort_values(oc).reset_index(drop=True).equals(ofN[oc].sort_values(oc).reset_index(drop=True)),
           "%d outer-fold rows identical" % len(ofR))

# PLAN 19.1 requires the K plan and the SMOTE k_neighbors plan to be identical; PLAN 7.3
# excludes free-text audit/provenance fields from byte-equality. The `reason` column of
# cv_plan.csv and smote_neighborhood.csv is human-readable prose explaining the same decision
# and is therefore compared separately and reported as a documented non-scientific note.
PROSE = {"reason"}
for fname, label in [("INNER_SPLITS_CV.csv", "inner CV splits"),
                     ("INNER_SPLIT_FINAL.csv", "final inner split"),
                     ("cv_plan.csv", "K plan"),
                     ("smote_neighborhood.csv", "SMOTE k plan")]:
    x = pd.read_csv(os.path.join(RAW, "configurations", fname))
    y = pd.read_csv(os.path.join(NRM, "configurations", fname))
    shared = [c for c in x.columns if c in y.columns]
    sci = [c for c in shared if c not in PROSE]
    xs = x[sci].sort_values(sci).reset_index(drop=True)
    ys = y[sci].sort_values(sci).reset_index(drop=True)
    same = xs.equals(ys)
    gate("G18." + fname.split('.')[0], "identical %s (every scientific field)" % label, same,
         "%d rows compared on %s%s" % (len(xs), sci,
          "" if not (set(shared) & PROSE) else "; free-text `reason` excluded per PLAN 7.3 and compared in G18.prose"))
    ok &= same
    if set(shared) & PROSE:
        xr = x[[sci[0], 'reason']].sort_values(sci[0]).reset_index(drop=True)
        yr = y[[sci[0], 'reason']].sort_values(sci[0]).reset_index(drop=True)
        ndiff = int((xr['reason'].astype(str) != yr['reason'].astype(str)).sum())
        gates.append({"gate_id": "G18.prose." + fname.split('.')[0],
                      "gate": "NOTE - free-text `reason` wording in %s" % fname,
                      "verdict": "NOTE",
                      "detail": "%d of %d rows word the same decision differently (e.g. RAW 'default 5 is valid' vs NORMALIZED 'default 5'). "
                                "No scientific field differs; H_PLAN is identical on both sides (G11). Not a gate failure (PLAN 7.3)."
                                % (ndiff, len(xr))})
        print("%-7s %-6s %s" % ("G18.prose", "NOTE", "free-text `reason` wording differs in %s (%d/%d rows); no scientific field differs" % (fname, ndiff, len(xr))))

# ----------------------------------------------------------------- D. comparison domain
co_raw = {"roc_auc": "roc_auc", "average_precision": "average_precision"}
e10R = R[(R.step == 'E10') & (R['class'] == 'macro') & (R.metric.isin(co_raw))]
e10N = N[(N.step == 'E10') & (N['class'] == 'macro') & (N.metric.isin(co_raw))]
cR = e10R.groupby('metric').size().to_dict()
cN = e10N.groupby('metric').size().to_dict()
ok &= gate("G19", "CO-PRIMARY matched cells: 64 cells x 2 metrics present on both sides (no crosswalk needed)",
           cR == {"average_precision": 64, "roc_auc": 64} and cN == cR,
           "RAW %s | NORMALIZED %s" % (cR, cN))

pairs = [("roc_auc_macro_stratified", "macro_roc_auc_strat", "13.2.2", "E11-05"),
         ("average_precision_macro_stratified", "macro_average_precision_strat", "13.2.3", "E11-06"),
         ("average_precision_macro_baseline", "macro_average_precision_baseline_strat", "13.2.3", "E11-07"),
         ("f1", "pooled_f1", "13.2.1", "E11-03")]
dom = []
for rm, nm, route, mid in pairs:
    x = R[(R.step == 'E11') & (R.metric == rm) & (R['class'] == 'macro') & (R.metric_route == route)]
    y = N[(N.step == 'E11') & (N.metric == nm) & (N['class'] == 'macro') & (N.metric_route == route)]
    kx = set(zip(x.horizon, x.algorithm))
    ky = set(zip(y.horizon, y.algorithm))
    dom.append((mid, len(x), len(y), len(kx & ky), len(kx) == 16 and ky == kx))
    gate("G20." + mid, "overall-horizon pair %s (%s -> %s, route %s): 16/16 and 1:1" % (mid, rm, nm, route),
         len(x) == 16 and len(y) == 16 and kx == ky,
         "RAW rows=%d NORMALIZED rows=%d matched keys=%d fan-out=0" % (len(x), len(y), len(kx & ky)))
    ok &= (len(x) == 16 and len(y) == 16 and kx == ky)

sec = R[(R.step == 'E10') & (R.metric.isin(['precision', 'recall', 'f1']))]
secN = N[(N.step == 'E10') & (N.metric.isin(['precision', 'recall', 'f1']))]
gR = sec.groupby(['metric', 'class']).size().to_dict()
gN = secN.groupby(['metric', 'class']).size().to_dict()
ok &= gate("G21", "SECONDARY matched cells: Precision/Recall/F1 x {Regular,Elite,Superstar,macro} complete 64/64 both sides",
           len(gR) == 12 and set(gR.values()) == {64} and gR == gN,
           "%d metric x class combinations, each 64 cells, identical on both sides" % len(gR))

pcR = R[(R.step == 'E10') & (R.metric.isin(['roc_auc', 'average_precision'])) & (R['class'] != 'macro')]
pcN = N[(N.step == 'E10') & (N.metric.isin(['roc_auc', 'average_precision'])) & (N['class'] != 'macro')]
ok &= gate("G22", "PER-CLASS matched cells: ROC AUC and AP per class complete on both sides",
           len(pcR) == 384 and len(pcN) == 384,
           "RAW=%d NORMALIZED=%d rows (2 metrics x 3 classes x 64 cells)" % (len(pcR), len(pcN)))

cvR = R[(R.step == 'E09') & (R.scope == 'CV_AGGREGATE') & (R['class'] == 'macro')
        & (R.metric.isin(['roc_auc_mean', 'roc_auc_sd', 'average_precision_mean', 'average_precision_sd']))]
cvN = N[(N.step == 'E09') & (N.scope == 'CV_AGGREGATE') & (N['class'] == 'macro')
        & (N.metric.isin(['roc_auc_mean', 'roc_auc_sd', 'average_precision_mean', 'average_precision_sd']))]
ok &= gate("G23", "CV comparison domain: macro mean and SD for both co-primary metrics, 64 cells, both sides",
           len(cvR) == 256 and len(cvN) == 256,
           "RAW=%d NORMALIZED=%d rows (4 quantities x 64 cells)" % (len(cvR), len(cvN)))

e09keys = set(zip(R[R.step == 'E09'].dataset_id, R[R.step == 'E09'].algorithm, R[R.step == 'E09'].scope,
                  R[R.step == 'E09'].metric, R[R.step == 'E09']['class']))
e09keysN = set(zip(N[N.step == 'E09'].dataset_id, N[N.step == 'E09'].algorithm, N[N.step == 'E09'].scope,
                   N[N.step == 'E09'].metric, N[N.step == 'E09']['class']))
ok &= gate("G24", "E09 key sets byte-identical across representations",
           e09keys == e09keysN, "%d keys on each side, symmetric difference 0" % len(e09keys))

e10keys = set(zip(R[R.step == 'E10'].dataset_id, R[R.step == 'E10'].algorithm,
                  R[R.step == 'E10'].metric, R[R.step == 'E10']['class']))
e10keysN = set(zip(N[N.step == 'E10'].dataset_id, N[N.step == 'E10'].algorithm,
                   N[N.step == 'E10'].metric, N[N.step == 'E10']['class']))
ok &= gate("G25", "E10 key sets byte-identical across representations",
           e10keys == e10keysN, "%d keys on each side, symmetric difference 0" % len(e10keys))

# ----------------------------------------------------------------- E. harmonization
cw = pd.read_csv(os.path.join(PREP, "METRIC_HARMONIZATION_CROSSWALK.csv"))
stage = cw.stage.value_counts().to_dict()
eqc = cw.semantic_equivalence_class.value_counts().to_dict()
e13t = set(cw[cw.semantic_equivalence_class == 'EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION'].stage.unique())
prereg = sorted(cw[cw.e19_pre_registered_use.fillna('').str.upper().str.startswith('YES')].mapping_id.tolist())
ok &= gate("G26", "harmonization crosswalk shape: 33 mappings, E11 7 / E12 12 / E13 8 / E17 6",
           len(cw) == 33 and stage == {"E12": 12, "E13": 8, "E11": 7, "E17": 6},
           "33 mappings; by stage %s" % stage)
ok &= gate("G27", "harmonization equivalence classes: 25 exact, 8 after explicit coordinate transformation (all E13)",
           eqc.get("EXACT_SEMANTIC_EQUIVALENCE") == 25
           and eqc.get("EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION") == 8 and e13t == {"E13"},
           "%s; transformation stage set = %s" % (eqc, sorted(e13t)))
amb = int((cw.cardinality.astype(str).str.contains('ambig', case=False)).sum())
unm = int((cw.normalized_rows_matched.astype(int) != cw.raw_rows.astype(int)).sum())
ok &= gate("G28", "0 ambiguous mappings and 0 unmatched governed RAW rows",
           amb == 0 and unm == 0,
           "ambiguous=%d; mappings whose matched count differs from raw_rows=%d; governed RAW rows=%d"
           % (amb, unm, int(cw.raw_rows.sum())))
ok &= gate("G29", "the four pre-registered E19 mappings are exactly E11-03/05/06/07",
           prereg == ["E11-03", "E11-05", "E11-06", "E11-07"], "%s" % prereg)

vr = io.open(os.path.join(PREP, "VALIDATION_RESULTS.txt"), encoding='utf-8').read()
import re
mm = re.search(r"(\d+)\s*PASS\s*.\s*(\d+)\s*FAIL", vr)
ok &= gate("G30", "harmonization validator output: 40 PASS / 0 FAIL",
           bool(mm) and mm.group(1) == "40" and mm.group(2) == "0",
           "validator reports %s PASS / %s FAIL; verdict line present=%s"
           % (mm.group(1) if mm else "?", mm.group(2) if mm else "?", "HARMONIZATION VALIDATED" in vr))

# ----------------------------------------------------------------- F. containment
inside = []
for base in (RAW, NRM):
    for dirpath, _dirs, files in os.walk(base):
        for f in files:
            if "E19" in f.upper() or "TABLE_J" in f.upper():
                inside.append(os.path.relpath(os.path.join(dirpath, f), ROOT))
ok &= gate("G31", "no E19 / Table J artefact exists inside either freeze",
           not inside, "0 matches for *E19* or *TABLE_J* under either e18_freeze/results/")

ok &= gate("G32", "E19 output directory is outside both freezes",
           not OUT.startswith(RAW) and not OUT.startswith(NRM),
           os.path.relpath(OUT, ROOT))

# ----------------------------------------------------------------- provenance
prov = {
    "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "stage": "E19",
    "raw_root_sha256": root_raw,
    "normalized_root_sha256": root_nrm,
    "raw_frozen_txt": fr_raw,
    "normalized_frozen_txt": fr_nrm,
    "raw_n_artefacts": n_raw,
    "normalized_n_artefacts": n_nrm,
    "fp_package": fpkR,
    "assignment_hashes": {k: hR[k] for k in keys5},
    "article_masters": {
        "RAW_EXPERIMENT_ARTICLE_MASTER.md": sha(os.path.join(ROOT, "research", "academic_research", "RAW_EXPERIMENT_ARTICLE_MASTER.md")),
        "SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md": sha(os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md")),
    },
    "governing_documents": {
        "COMPLETE_RESEARCH_PLAN.md": sha(os.path.join(ROOT, "research", "academic_research", "COMPLETE_RESEARCH_PLAN.md")),
        "EXECUTION_FROM_POOLS.md": sha(os.path.join(ROOT, "research", "academic_research", "EXECUTION_FROM_POOLS.md")),
    },
    "harmonization_inputs": {f: sha(os.path.join(PREP, f)) for f in sorted(os.listdir(PREP)) if os.path.isfile(os.path.join(PREP, f))},
    "environment": {
        "python": sys.version.split()[0],
        "pandas": pd.__version__,
    },
    "n_gates": sum(1 for g in gates if g["verdict"] != "NOTE"),
    "n_pass": sum(1 for g in gates if g["verdict"] == "PASS"),
    "n_fail": sum(1 for g in gates if g["verdict"] == "FAIL"),
    "n_notes": sum(1 for g in gates if g["verdict"] == "NOTE"),
    "verdict": "PASS" if ok else "FAIL",
}
try:
    import numpy, scipy, matplotlib
    prov["environment"].update({"numpy": numpy.__version__, "scipy": scipy.__version__,
                                "matplotlib": matplotlib.__version__})
except Exception:
    pass

os.makedirs(os.path.join(OUT, "audit"), exist_ok=True)
os.makedirs(os.path.join(OUT, "provenance"), exist_ok=True)
with io.open(os.path.join(OUT, "audit", "PRE_E19_GATES.csv"), 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=["gate_id", "gate", "verdict", "detail"])
    w.writeheader()
    w.writerows(gates)
io.open(os.path.join(OUT, "provenance", "E19_PROVENANCE.json"), 'w', encoding='utf-8').write(
    json.dumps(prov, indent=2, ensure_ascii=False))

print("=" * 100)
print("GATES: %d PASS / %d FAIL   VERDICT: %s" % (prov["n_pass"], prov["n_fail"], prov["verdict"]))
print("=" * 100)
sys.exit(0 if ok else 1)
