# -*- coding: utf-8 -*-
"""E19 stage 10 - seal the E19 outputs as the authoritative H3 result set.

Follows the project's existing integrity convention: an ARTEFACT_MANIFEST.csv of
path,size_bytes,sha256,producing_step, a root hash over `path\\0size\\0sha256\\n` lines in
manifest order, and a FROZEN.txt header. Neither representation freeze is touched.

Usage:  python -I e19_10_seal.py "<Final Data root>"
"""
import csv, hashlib, io, json, os, platform, sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
PROV = os.path.join(OUT, "provenance")
PREP = os.path.join(ROOT, "research", "academic_research", "E19_PREPARATION")

RAW_ROOT = "01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5"
NRM_ROOT = "5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f"

# Superseded E19 roots, newest-first, exactly as the two representation freezes carry their own
# supersedes_root chain (PLAN 1634). This is an explicit list, never auto-appended, so re-running
# the seal without an intervening amendment is idempotent and cannot grow the chain spuriously.
SUPERSEDES = [
    "b0c07bee4939a78813a01e08ad24832ad3c9d64c9982a1f97aec9fd8fe2e53a4",
]

# Dated amendment register for this sealed set, newest-first. Documentation-only amendments are
# recorded here; a scientific amendment would additionally require re-running the stage.
AMENDMENTS = [
    ("2026-10-21", "documentation-only",
     "Corrected misleading `league-season reference` terminology in E19_ARTICLE_MASTER.md "
     "(section 2.1 representation row, and limitation L4). The NORMALIZED reference population "
     "is, for a given coarse position and calendar season, the qualifying same-position "
     "player-season rows of that season pooled across the eight universe competitions; there "
     "are no league-specific normalization parameters. The replaced wording could be read as "
     "implying that normalization parameters were computed separately within each league x "
     "season. No scientific quantity changed: no metric, no paired delta, no Table J value, no "
     "figure, no feature-selection or SHAP comparison, no misclassification count and not the "
     "H3 verdict. Supersedes root b0c07bee...e53a4. Added in the same amendment: "
     "E19_DELIVERABLE_CROSSWALK.md, a documentation-only reconciliation of the deliverable "
     "names anticipated by EXECUTION_FROM_POOLS.md with the delivered files."),
]
MASTERS = {
    "RAW article master": os.path.join(ROOT, "research", "academic_research",
                                       "RAW_EXPERIMENT_ARTICLE_MASTER.md"),
    "NORMALIZED article master": os.path.join(ROOT, "sagi_pool",
                                              "SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md"),
    "governing plan": os.path.join(ROOT, "research", "academic_research",
                                   "COMPLETE_RESEARCH_PLAN.md"),
}
STEP = [("tables/TABLE_J_representation_comparison.csv", "E19-05"),
        ("tables/", "E19-01..04"), ("data/", "E19-01/E19-04"), ("figures/", "E19-06"),
        ("audit/PRE_E19_GATES.csv", "E19-00"), ("audit/E19_VALIDATION", "E19-VALIDATE"),
        ("audit/E19_H3_VERDICT.json", "E19-05"), ("audit/", "E19-01..04"),
        ("supplementary/", "E19-07 (supplementary, outside E19)"),
        ("scripts/", "E19-source"), ("provenance/", "E19-10"),
        ("E19_ARTICLE_MASTER.md", "E19-09"), ("E19_FINDINGS.md", "E19-09"),
        ("E19_METHODS.md", "E19-08"), ("E19_VALIDATION_REPORT.md", "E19-08"),
        ("PRE_E19_GATE_REPORT.md", "E19-08"), ("README.md", "E19-08"),
        ("E19_DELIVERABLE_CROSSWALK.md", "E19-10 (documentation)")]
SKIP = {"ARTEFACT_MANIFEST.csv", "E19_FROZEN.txt"}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def step_for(rel):
    for pre, s in STEP:
        if rel == pre or (pre.endswith("/") and rel.startswith(pre)) or rel.startswith(pre):
            return s
    return "E19"


rows = []
for dp, dirs, fs in os.walk(OUT):
    dirs[:] = [d for d in dirs if d != "__pycache__"]
    for f in sorted(fs):
        if f in SKIP or f.endswith(".pyc"):
            continue
        fp = os.path.join(dp, f)
        rel = os.path.relpath(fp, OUT).replace("\\", "/")
        # the three sealing artefacts are written AFTER the manifest and are therefore
        # excluded from it, exactly as ARTEFACT_MANIFEST.csv / FROZEN.txt are in the two
        # representation freezes
        if rel.startswith(("provenance/E19_ARTEFACT_MANIFEST", "provenance/E19_FROZEN",
                           "provenance/E19_PROVENANCE_SEALED")):
            continue
        rows.append({"path": rel, "size_bytes": os.path.getsize(fp), "sha256": sha(fp),
                     "producing_step": step_for(rel)})
rows.sort(key=lambda r: r["path"])

h = hashlib.sha256()
for r in rows:
    h.update(("%s\0%d\0%s\n" % (r["path"], r["size_bytes"], r["sha256"])).encode("utf-8"))
root = h.hexdigest()

man = os.path.join(PROV, "E19_ARTEFACT_MANIFEST.csv")
with io.open(man, 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=["path", "size_bytes", "sha256", "producing_step"])
    w.writeheader(); w.writerows(rows)

VJ = json.load(io.open(os.path.join(OUT, "audit", "E19_VALIDATION.json"), encoding='utf-8'))
HJ = json.load(io.open(os.path.join(OUT, "audit", "E19_H3_VERDICT.json"), encoding='utf-8'))
utc = VJ["utc"]

frozen = """utc: %s
stage: E19
stage_label: RAW versus NORMALIZED representation comparison (H3)
researcher: Sagi Horowitz
n_artefacts: %d
root_sha256: %s
supersedes_root: %s
direction_definition: DELTA = NORMALIZED - RAW
h3_label: %s
source_raw_freeze_root_sha256: %s
source_normalized_freeze_root_sha256: %s
raw_artefacts_verified: 249/249, 0 mismatches
normalized_artefacts_verified: 168/168, 0 mismatches
pre_execution_gates: 38 PASS / 0 FAIL / 2 NOTE
validation_gates: %d PASS / %d FAIL
harmonization_validator: 40 PASS / 0 FAIL
inferential_representation_test: NONE (PLAN 19.4 registers none; none was added)
schema_version: 1.0

This directory is the authoritative H3 result set. It is a read-only comparison of two
already-frozen representation-specific result sets. Nothing inside either
e18_freeze/results/ tree was modified, re-run, re-tuned or re-evaluated in producing it,
and no E19 artefact was written inside either freeze.

Sealing E19 does not alter, supersede or reopen either representation-specific freeze.
Each arm's H1, H2 and H2B verdicts stand exactly as frozen in its own article master.

supersedes_root holds the chain of every root this sealed set has had, newest-first, so the
lineage back to the original seal stays auditable across this and any future amendment. The
amendment register below records why each superseded root was replaced.

AMENDMENT REGISTER
%s
To re-verify: recompute each manifest entry's sha256, then hash the concatenation of
"<path>\\0<size_bytes>\\0<sha256>\\n" lines in manifest order and compare with root_sha256.
""" % (utc, len(rows), root, ",".join(SUPERSEDES) if SUPERSEDES else "(none - original seal)",
       HJ["H3_LABEL"], RAW_ROOT, NRM_ROOT, VJ["n_pass"], VJ["n_fail"],
       "".join("\n%s  [%s]\n%s\n" % (d, k, t) for d, k, t in AMENDMENTS)
       if AMENDMENTS else "\n(none)\n")
io.open(os.path.join(PROV, "E19_FROZEN.txt"), 'w', encoding='utf-8', newline='\n').write(frozen)

prov = {
    "utc": utc, "stage": "E19", "h3_label": HJ["H3_LABEL"],
    "direction_definition": "DELTA = NORMALIZED - RAW",
    "e19_root_sha256": root, "n_e19_artefacts": len(rows),
    "supersedes_root": SUPERSEDES,
    "amendments": [{"date": d, "kind": k, "statement": t} for d, k, t in AMENDMENTS],
    "source_freezes": {
        "RAW": {"path": "research/academic_research/04_raw_E11_E18/e18_freeze/results/",
                "root_sha256": RAW_ROOT, "n_artefacts": 249, "verified_mismatches": 0},
        "NORMALIZED": {"path": "sagi_pool/SAGI_NORMALIZED_E10_E18/e18_freeze/results/",
                       "root_sha256": NRM_ROOT, "n_artefacts": 168, "verified_mismatches": 0},
    },
    "source_documents": {k: {"path": os.path.relpath(p, ROOT).replace("\\", "/"),
                             "sha256": sha(p) if os.path.exists(p) else None}
                         for k, p in MASTERS.items()},
    "harmonization_inputs": {
        f: sha(os.path.join(PREP, f))
        for f in ["METRIC_HARMONIZATION_CROSSWALK.csv", "METRIC_HARMONIZATION.md",
                  "VALIDATION_RESULTS.txt", "STAGE_COVERAGE.csv", "E19_READINESS.md",
                  "CHECKSUM_INVENTORY.csv", "validate_harmonization.py"]
        if os.path.exists(os.path.join(PREP, f))},
    "scripts": {r["path"]: r["sha256"] for r in rows if r["path"].startswith("scripts/")},
    "outputs": {r["path"]: {"sha256": r["sha256"], "size_bytes": r["size_bytes"],
                            "producing_step": r["producing_step"]} for r in rows},
    "gates": {"pre_execution": "38 PASS / 0 FAIL / 2 NOTE",
              "validation": "%d PASS / %d FAIL" % (VJ["n_pass"], VJ["n_fail"]),
              "harmonization_validator": "40 PASS / 0 FAIL"},
    "environment": {"python": sys.version.split()[0], "platform": platform.platform(),
                    "invocation": "python -I",
                    "note": "PLAN 19.1 explicitly excludes the environment from the list of "
                            "things that must be identical across the two arms"},
    "immutability": ("E19 is sealed as the authoritative H3 result set. Neither "
                     "representation-specific freeze was modified; no E19 artefact lies inside "
                     "either freeze; each arm's H1/H2/H2B verdicts are unchanged."),
}
io.open(os.path.join(PROV, "E19_PROVENANCE_SEALED.json"), 'w', encoding='utf-8').write(
    json.dumps(prov, indent=2, ensure_ascii=False))

print("sealed %d E19 artefacts" % len(rows))
print("E19 root_sha256: %s" % root)
print("manifest: provenance/E19_ARTEFACT_MANIFEST.csv")
print("seal:     provenance/E19_FROZEN.txt")
print("record:   provenance/E19_PROVENANCE_SEALED.json")
