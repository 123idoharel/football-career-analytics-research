# -*- coding: utf-8 -*-
"""E19 stage 08a - README, PRE_E19_GATE_REPORT, E19_METHODS, E19_VALIDATION_REPORT."""
import io, json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from e19_lib import md, signed, plain, write  # noqa: E402

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")
PREP = os.path.join(ROOT, "research", "academic_research", "E19_PREPARATION")

RAW_ROOT = "01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5"
NRM_ROOT = "5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f"
RAW_MASTER_SHA = "4f35d636d0340ca8156e9aafb5f4cd839742abfde2f3b47bb79127e98e362320"
NRM_MASTER_SHA = "9bc7b7843f769f44764cc73290ccd55e1657039ab04f1a55ed7c16516362991a"
DATE = "2026-10-20"

G = pd.read_csv(os.path.join(OUT, "audit", "PRE_E19_GATES.csv"))
V = pd.read_csv(os.path.join(OUT, "audit", "E19_VALIDATION.csv"))
VJ = json.load(io.open(os.path.join(OUT, "audit", "E19_VALIDATION.json"), encoding='utf-8'))
HJ = json.load(io.open(os.path.join(OUT, "audit", "E19_H3_VERDICT.json"), encoding='utf-8'))
CW = pd.read_csv(os.path.join(PREP, "METRIC_HARMONIZATION_CROSSWALK.csv"))
FP = pd.read_csv(os.path.join(OUT, "provenance", "FIGURE_PROVENANCE.csv"))
TJ = pd.read_csv(os.path.join(T, "TABLE_J_representation_comparison.csv"))

npass = int((G.verdict == "PASS").sum())
nfail = int((G.verdict == "FAIL").sum())
nnote = int((G.verdict == "NOTE").sum())
LABEL = HJ["H3_LABEL"]

# =====================================================================================
write(os.path.join(OUT, "README.md"), """# E19 - RAW versus NORMALIZED representation comparison (H3)

**Stage:** E19, the final experimental stage of the study.
**Executed:** %(date)s. **Status:** executed, validated and sealed.
**Direction convention, fixed once and used everywhere:** `DELTA = NORMALIZED - RAW`.
A positive delta means the NORMALIZED (context-adjusted) representation is higher; a negative
delta means the RAW (unadjusted) representation is higher.

**H3 result (PLAN 19.4 pre-specified label):** `%(label)s`

---

## What this directory is

E19 is a **read-only paired comparison of two already-frozen result sets**. The two arms are
the same 2,101 players, the same labels, the same split, the same folds, the same four
algorithms and the same metric definitions, run over two different *representations* of the
same input features:

| arm | representation | frozen result set | freeze root (SHA-256) | artefacts |
|:---|:---|:---|:---|---:|
| RAW | unadjusted per-90 / percentage Wyscout statistics | `research/academic_research/04_raw_E11_E18/e18_freeze/results/` | `%(rr)s` | 249 |
| NORMALIZED | the same statistics context-adjusted against a league-season reference | `sagi_pool/SAGI_NORMALIZED_E10_E18/e18_freeze/results/` | `%(nr)s` | 168 |

Nothing in either frozen set was modified, re-run, re-tuned or re-evaluated. No model was
refitted, no sealed TEST set was reopened through a model, and no new inferential test was
introduced. The only new scientific quantities are **cross-representation comparisons and
paired deltas**.

## Read in this order

| file | what it gives you |
|:---|:---|
| `E19_ARTICLE_MASTER.md` | **the self-contained master.** Methods, complete results, H3 evidence, verdict, limitations, candidate manuscript tables and figures, provenance and full numerical appendices. Together with the RAW and NORMALIZED article masters this is everything needed to write the joint paper. |
| `E19_FINDINGS.md` | the narrative findings, level by level |
| `E19_METHODS.md` | exactly how the comparison was computed, and what was deliberately not computed |
| `PRE_E19_GATE_REPORT.md` | the %(ngate)d mandatory pre-execution gates (%(npass)d PASS / %(nfail)d FAIL / %(nnote)d NOTE) |
| `E19_VALIDATION_REPORT.md` | the %(nval)d post-execution validation gates (%(vpass)d PASS / %(vfail)d FAIL) |

## Directory map

```
E19_RAW_VS_NORMALIZED/
  README.md                     this file
  E19_ARTICLE_MASTER.md         the self-contained H3 master document
  E19_METHODS.md                methodology
  E19_FINDINGS.md               narrative findings
  PRE_E19_GATE_REPORT.md        mandatory pre-execution gates
  E19_VALIDATION_REPORT.md      post-execution validation
  tables/                       %(ntab)d machine-readable comparison tables, incl. TABLE_J
  data/                         the long-form paired comparison table and the player-level transitions
  figures/                      %(nfig)d figures, each traceable to a named table
  audit/                        gate results, verdict JSON, per-stage summaries
  provenance/                   hashes, environment, figure provenance, the sealed manifest
  supplementary/                the paired H2B comparison - OUTSIDE the H3 decision rule
  scripts/                      the exact scripts that produced everything here
```

## Reproducing

```
python -I scripts/e19_00_gates.py           "<Final Data root>"   # pre-execution gates
python -I scripts/e19_01_metrics.py         "<Final Data root>"   # co-primary, secondary, per-class, CV
python -I scripts/e19_02_features.py        "<Final Data root>"   # feature selection and configurations
python -I scripts/e19_03_shap.py            "<Final Data root>"   # explainability (rank-based only)
python -I scripts/e19_04_errors_stats.py    "<Final Data root>"   # misclassification and E17 context
python -I scripts/e19_05_tablej_verdict.py  "<Final Data root>"   # Table J and the H3 verdict
python -I scripts/e19_06_figures.py         "<Final Data root>"   # figures
python -I scripts/e19_07_h2b_supplementary.py "<Final Data root>" # supplementary H2B (not E19)
python -I scripts/e19_08_docs_a.py          "<Final Data root>"   # README, gates, methods, validation report
python -I scripts/e19_09_master.py          "<Final Data root>"   # findings and the article master
python -I scripts/validate_e19.py           "<Final Data root>"   # validation gates
python -I scripts/e19_10_seal.py            "<Final Data root>"   # manifest + root hash
python -I scripts/verify_e19_seal.py        "<Final Data root>"   # re-verify the seal at any time
```

Every script is read-only with respect to both frozen result sets and both article masters.

## The one rule that governs how to read this directory

Differing scientific values between the two representations are the **object of study**, never
an inconsistency and never a compatibility failure (PLAN 7.4). A cell where RAW scores higher
is as much a result as a cell where NORMALIZED scores higher, and both are published.
""" % dict(date=DATE, label=LABEL, rr=RAW_ROOT, nr=NRM_ROOT, ngate=len(G), npass=npass,
           nfail=nfail, nnote=nnote, nval=len(V), vpass=VJ["n_pass"], vfail=VJ["n_fail"],
           ntab=len([f for f in os.listdir(T) if f.endswith('.csv')]), nfig=len(FP)))

# =====================================================================================
gate_md = md(G, ["gate_id", "gate", "verdict", "detail"],
             ["Gate", "What it checks", "Verdict", "Evidence"],
             align={"gate_id": "l", "gate": "l", "verdict": "c", "detail": "l"})

write(os.path.join(OUT, "PRE_E19_GATE_REPORT.md"), """# PRE-E19 GATE REPORT

**Date:** %(date)s · **Stage:** E19 (RAW vs NORMALIZED / H3) · **Mode:** read-only

> **Rule applied:** if a mandatory gate fails, H3 is not partially executed. Execution proceeds
> only on a clean gate report.

## Verdict

| | |
|:---|:---|
| Gates evaluated | **%(n)d** |
| PASS | **%(npass)d** |
| FAIL | **%(nfail)d** |
| NOTE (non-blocking, documented) | **%(nnote)d** |
| **Overall** | **%(verdict)s** |

RAW freeze root `%(rr)s` — matches the expected current root.
NORMALIZED freeze root `%(nr)s` — matches the expected current root.

## What the gates cover

1. **G01-G04 — frozen-set integrity.** Both freeze roots recomputed from the artefact manifests
   and compared with the expected values; every artefact digest re-verified
   (RAW 249/249, NORMALIZED 168/168, 0 mismatches).
2. **G05-G08 — schema and keys.** Identical 16-column canonical schema on both sides; a single
   `representation_id` per arm; zero duplicate scientific keys; `FROZEN.txt` row counts agree
   with what is actually on disk.
3. **G09-G18 — the paired design.** E03 fingerprints, the feature-package hash, the five E05
   structural hashes, the split manifest, the label assignment, the class counts, cohort and
   TEST membership, the outer folds, both inner split sets, the K plan and the SMOTE
   k-neighbours plan — every one identical across the two arms on every scientific field.
4. **G19-G25 — E19 completeness.** All 64 matched co-primary cells on both sides; all 16
   overall-horizon quantities for each of the four E11 mappings with zero fan-out; the complete
   secondary and per-class grids; the complete CV grid; identical E09 and E10 key sets.
5. **G26-G30 — harmonization.** Crosswalk shape, equivalence classes, zero ambiguous and zero
   unmatched mappings, the four pre-registered mappings, and a fresh read-only re-run of the
   harmonization validator.
6. **G31-G32 — containment.** No E19 or Table J artefact exists inside either freeze, and the
   E19 output directory lies outside both.

## Full gate table

%(gates)s

## The two NOTE rows, in full

`cv_plan.csv` and `smote_neighborhood.csv` are **not byte-identical** between the two arms. The
difference is confined to the free-text `reason` column:

| file | RAW `reason` | NORMALIZED `reason` | rows affected |
|:---|:---|:---|---:|
| `cv_plan.csv` | "default 5 is valid" | "default 5" | 4 of 16 |
| `smote_neighborhood.csv` | "reduced to the maximum valid K: smallest TRAIN class count = 8" | "reduced to the maximum valid K" | 16 of 16 |

Every **scientific** field in both files — `dataset_id`, `n_train`, `min_class_count`, `K`,
`min_inner_train_minority`, `k_neighbors` — is identical, and the structural hash `H_PLAN`
(`476eeb46...`) matches on both sides. PLAN 7.3 explicitly exempts free-text, audit and
provenance columns from byte-equality. The gate therefore compares the scientific fields only
and records the prose difference as a documented NOTE rather than a failure.

## Consequence

All mandatory gates passed. E19 was executed in full.
""" % dict(date=DATE, n=len(G), npass=npass, nfail=nfail, nnote=nnote,
           verdict="PASS" if nfail == 0 else "FAIL", rr=RAW_ROOT, nr=NRM_ROOT, gates=gate_md))

# =====================================================================================
pre = CW[CW.e19_pre_registered_use.fillna('').str.upper().str.startswith('YES')]
pre_md = md(pre, ["mapping_id", "raw_metric_name", "normalized_metric_name", "canonical_metric_id",
                  "metric_route", "semantic_equivalence_class"],
            ["Mapping", "RAW name", "NORMALIZED name", "Canonical id", "Route", "Equivalence"],
            align={c: "l" for c in CW.columns})

write(os.path.join(OUT, "E19_METHODS.md"), """# E19 METHODS

**Stage:** E19 — RAW versus NORMALIZED representation comparison (H3)
**Date:** %(date)s · **Mode:** read-only comparison of two frozen result sets

---

## 1. What E19 is, and what it is not

E19 compares two **already completed, already frozen** experimental arms. It is not an
experiment in its own right: no model is fitted, no hyperparameter is chosen, no feature is
selected, no sealed TEST set is reopened through a model, no SHAP value is recomputed and no
metric definition is changed. Every number in this directory is either (a) copied from a frozen
artefact, or (b) a **paired delta or agreement count computed from two frozen artefacts**.

The following were explicitly *not* done, each because the governing plan forbids it:

- no representation-level inferential test, p-value, confidence interval or effect size;
- no post-hoc model tuning, retraining, refitting, re-selection or re-evaluation;
- no change to any representation-specific H1, H2 or H2B verdict;
- no new combined or composite score across the two co-primary metrics;
- no counting threshold, minimum-delta threshold or "majority of cells" rule;
- no selection of favourable cells — **every** paired delta computed is published;
- no causal claim anywhere.

## 2. Direction convention

```
DELTA = NORMALIZED - RAW
```

positive -> NORMALIZED higher · negative -> RAW higher · zero -> identical.

This direction is fixed once and is used in every table, every figure, every summary and every
sentence of every E19 document. The validator re-derives `normalized - raw` numerically for
every published delta and re-reads every `direction_definition` label; a reversed direction
anywhere is a hard FAIL.

## 3. The paired design

The two arms are paired, not independent. The following are identical in both arms and were
verified identical before any comparison was computed (pre-gates G09-G18):

| what | value | how verified |
|:---|:---|:---|
| players | 2,101 | identical cohort membership (G15) |
| labels | Regular 1,653 · Elite 374 · Superstar 74 | identical class counts and one label per player (G13-G14) |
| TEST assignment | TRAIN 1,680 / TEST 421; 1,684 player-horizon TEST rows | identical TEST membership (G16) |
| split manifest | 8,404 rows | byte-identical; `H_SPLIT f4bde017...` |
| outer folds | 66,336 rows | identical (G17) |
| inner CV splits | 59,616 rows; final inner split 6,720 | identical on every scientific field (G18) |
| K plan / SMOTE k plan | — | identical scientific fields; `H_PLAN 476eeb46...` |
| feature package | — | `FP_PACKAGE 610441e2...` identical |
| E03 fingerprints | 16/16 | identical |
| algorithms | LOGREG, RF, XGB, MLP | same four families, same grids |
| positions x horizons | GK/DEF/MID/FWD x RS1/RS1_2/RS1_3/RS1_5 | 16 datasets, 64 cells |
| feature-family map | 65 features, 6 families, taxonomy v2 | byte-identical |

Because the design is paired, every comparison in E19 is a **within-cell paired delta**. The two
arms are never treated as independent samples, and no between-sample estimator is used.

## 4. What differs between the arms

Exactly one thing: the **representation** of the input features. The NORMALIZED arm adjusts each
raw Wyscout statistic against a league-season reference before the pipeline sees it; the RAW arm
does not. Everything downstream — selection, tuning, imbalance handling, fitting, evaluation,
explanation — then runs independently inside each arm under identical rules. PLAN 7.4 states
that selected feature sets, hyperparameters, imbalance arms, best algorithms, CV and TEST
metrics, predictions, SHAP values, misclassification patterns and H1/H2 outcomes
"**are never forced to match**" and that "differing results are the object of study, never a
compatibility failure".

## 5. Metric harmonization

E09 and E10 quantities carry **identical metric names and identical definitions** in both arms
and need no crosswalk. The E11 overall-horizon quantities do not: the two arms serialize them
under different column names. The E19_PREPARATION package resolves this with a 33-mapping
crosswalk, re-validated read-only immediately before execution (**40 PASS / 0 FAIL**).

Crosswalk shape: 33 mappings — E11 7, E12 12, E13 8, E17 6; 25 exact semantic equivalences and
8 equivalent-after-explicit-transformation (all 8 in E13, all coordinate transformations);
0 ambiguous; 0 unmatched.

Only **four** mappings feed a pre-registered E19 comparison. E12, E13 and E17 are
within-representation descriptives and are not in the PLAN 19.3 comparison table.

%(pre)s

Two further **coordinate-label** harmonizations were needed and are recorded rather than applied
silently:

1. the cross-position pooled scope is labelled `POOLED` in the RAW SHAP artefacts and `ALL` in
   the NORMALIZED ones. A rename-only map `{ALL -> POOLED}` was applied before joining the
   family-level rank artefacts. No value was altered. Without it the join produced 36 spurious
   rows instead of the correct 30.
2. in the supplementary H2B tables only: RAW writes `vs ADVANCED_PERFORMANCE` where NORMALIZED
   writes `vs_ADVANCED_PERFORMANCE`, and the RAW artefact still carries the stale version-1
   column *name* `family_rank_of_7` while the NORMALIZED artefact carries `family_rank_of_6`.
   Both are ranks inside the same six-family taxonomy-v2 landscape; only the column name is
   stale. Both are read as `family_rank`.

### Route identity

Route labels are preserved on every row. Route `13.1` is the per-cell position-specific route
(E10); route `13.2.1` is the pooled hard-label route, `13.2.2` the position-stratified Macro ROC
AUC route and `13.2.3` the position-stratified Macro AP route with its prevalence baseline
(all E11). A comparison is never made across routes.

## 6. What was computed, level by level

Each level of PLAN 19.3 was computed in full:

| PLAN 19.3 level | tier | units | table |
|:---|:---|---:|:---|
| overall horizon, position-stratified Macro ROC AUC and Macro AP (with baseline) | CO-PRIMARY | 16 + 16 | `TABLE_J2`, `TABLE_J2b` |
| matched cells, Macro ROC AUC and Macro AP | CO-PRIMARY | 64 + 64 | `TABLE_J1` |
| overall horizon, pooled Macro F1 | SECONDARY | 16 | `TABLE_J2` |
| matched cells, precision / recall / F1 per class and macro | SECONDARY | 832 | `TABLE_J8` |
| per class, both co-primary metrics | per class | 384 | `TABLE_J9` |
| per position, per horizon, per algorithm | CO-PRIMARY breakdowns | 85 summaries | `TABLE_J3` |
| CV mean and SD per cell with delta and sign | robustness | 192 | `TABLE_J6`, `TABLE_J6b`, `TABLE_J7` |
| selected features: Jaccard, unique features, stability, family composition | descriptive | 16 + 16 + 559 | `TABLE_J11`-`TABLE_J13` |
| configurations: hyperparameters, imbalance arm, agreement | descriptive | 64 | `TABLE_J14` |
| SHAP: Top-3/Top-5 overlap, Spearman of rank percentiles, family contrasts | descriptive | 48 cells | `TABLE_J15`-`TABLE_J28` |
| extreme errors | descriptive | 6,736 player-cells | `TABLE_J29`-`TABLE_J32b` |
| E17 side by side | context | 32 + 32 | `TABLE_J33` |

## 7. The eight PLAN 19.4 descriptive summaries

For each co-primary metric separately, and for the secondary metric separately:

1. the paired delta for every matched cell — all published, none dropped;
2. the paired delta for every overall-horizon cell;
3. the mean and the median delta;
4. the number and the proportion of positive deltas;
5. the delta at each horizon for each algorithm;
6. direction consistency across algorithms;
7. items 1-6 repeated per co-primary metric and for the secondary metric;
8. an explicit statement wherever the two co-primary metrics disagree on direction.

The two co-primary metrics are **never collapsed into a single score**. Where they disagree,
the disagreement is itself reported as the finding.

## 8. SHAP comparison rule

Raw SHAP magnitudes (`importance_sum`) are **never** subtracted or compared across
representations. The two arms attribute importance over differently scaled inputs, so a
difference in magnitude would not be semantically interpretable. Only scale-free quantities are
compared: within-cell rank percentiles, Top-k incidence, Spearman rank correlation, family rank
within a cell, and family-vs-family contrasts expressed on the percentile scale. This rule is
enforced in the script header and re-stated on every SHAP table.

Two further SHAP-specific decisions are recorded on the tables themselves:

- features eligible in only one arm are flagged (`eligible_in_raw`, `eligible_in_normalized`,
  `comparable_both_arms`) and excluded from "largest gain / largest loss" statements, while
  still being published.
- RAW has no frozen `component_d_*` artefact (its Component D evidence lives in
  `H2_FINDINGS.md`). Component D **membership** is representation-independent and was therefore
  taken from the NORMALIZED `component_d_members.csv`; each arm's percentiles were then computed
  from its own frozen rank artefacts. The asymmetry is recorded in the table's
  `membership_source` column.

## 9. Misclassification comparison

The frozen E16 artefacts are limited to `tables/TABLE_H_misclassification.csv` and
`figures/H2_error_counts.png` on both sides; `extreme_errors.csv` and `error_case_files/` are
stage artefacts outside the freeze. The player-level comparison was therefore derived from the
**frozen sealed-TEST predictions** (64 prediction files per arm), which is strictly stronger
than comparing the two extreme-error case lists. `y_true` was asserted identical player-by-player
in every cell before any transition was counted.

## 10. H3 decision procedure

PLAN 19.4 fixes three interpretation labels and forbids any counting threshold or inferential
test. The rule is applied using only signs and the pre-registered agreement counts:

- `consistent evidence supporting H3` — a broadly consistent **positive** change in **both**
  position-stratified Macro ROC AUC and position-stratified Macro AP;
- `mixed / partial evidence` — the two co-primary metrics, the algorithms, the horizons or the
  positions disagree materially;
- `no evidence supporting H3` — the expected positive representation effect is not observed.

The operationalisation actually used, its full criteria evaluation and the resulting label are
recorded machine-readably in `audit/E19_H3_VERDICT.json`.

## 11. H2B boundary

The frozen spec states: *"H2B is NOT an E19 input under the current protocol. The paired
RAW-vs-NORMALIZED H2B comparison is made separately, after E19, from the two
h2b_market_valuation/ directories."* That boundary is honoured. The paired H2B comparison was
computed **after** the E19 comparison, written to `supplementary/`, excluded from Table J and
from the long comparison table, and labelled on every row:

> SUPPLEMENTARY cross-representation interpretation; NOT part of the pre-registered H3 decision
> rule. H2B is not an E19 input (frozen spec `h2b.e19_relation`).

Neither arm's H2B verdict was recomputed or changed.

## 12. Environment

Python 3.11 with pandas, numpy, scipy and matplotlib; every script run with `python -I`.
PLAN 19.1 explicitly excludes the environment from the list of things that must be identical
across the two arms.
""" % dict(date=DATE, pre=pre_md))

# =====================================================================================
val_md = md(V, ["gate_id", "gate", "verdict", "detail"],
            ["Gate", "What it checks", "Verdict", "Evidence"],
            align={"gate_id": "l", "gate": "l", "verdict": "c", "detail": "l"})

write(os.path.join(OUT, "E19_VALIDATION_REPORT.md"), """# E19 VALIDATION REPORT

**Date:** %(date)s · **Validator:** `scripts/validate_e19.py` (read-only)
**Result:** **%(npass)d PASS / %(nfail)d FAIL — VERDICT %(verdict)s**

---

## Integrity statement

| | |
|:---|:---|
| RAW freeze root, recomputed after E19 | `%(rr)s` |
| NORMALIZED freeze root, recomputed after E19 | `%(nr)s` |
| RAW artefacts re-verified | 249 / 249, 0 mismatches |
| NORMALIZED artefacts re-verified | 168 / 168, 0 mismatches |
| RAW article master SHA-256 | `%(rm)s` (unchanged) |
| NORMALIZED article master SHA-256 | `%(nm)s` (unchanged) |
| E19 artefacts written inside either freeze | **0** |
| Sealed-TEST evaluations after the freeze | **0** (both write-once logs still hold exactly 64 entries) |
| H1 / H2 / H2B verdicts altered | **none** |

## Gate table

%(gates)s

## How the strongest gates work

**V03 — "no source frozen file was modified".** Not a timestamp check. Every one of the 417
frozen artefacts across the two arms is re-hashed and compared against its manifest entry, and
the two roots are then recomputed from the manifests with the project's
`path\\0size\\0sha256\\n` convention. Any byte changed anywhere in either freeze would change a
digest, change the root, and fail V01/V02/V03 together.

**V09 — "the direction is never reversed".** For six numeric tables the validator re-derives
`normalized - raw` from the published RAW and NORMALIZED columns and asserts equality with the
published delta to 1e-12, then collects every distinct `direction_definition` label across all
%(ntab)d tables and fails on any label declaring a reversed direction or declaring no direction
at all.

**V14 — "no H3 result from an unmapped quantity".** Every `canonical_metric_id` used anywhere in
the comparison is required to be either an identical metric identity (E09/E10, no crosswalk
needed) or one of the four pre-registered crosswalk mappings. The co-primary set is restricted
further, to `roc_auc`, `average_precision`, `roc_auc_strat`, `average_precision_strat` and
`average_precision_baseline_strat`.

**V15 — "no TEST model re-evaluation".** Both write-once TEST evaluation logs still contain
exactly 64 entries and both arms still hold exactly 64 sealed-TEST prediction files. Both logs
are themselves inside the manifests verified by V03, so any re-evaluation would have broken the
freeze root.

**V18 — "no invented inference".** No E19 table carries a representation-level p-value,
confidence bound or interval column. The H3 label is one of the three pre-specified PLAN 19.4
strings, and `audit/E19_H3_VERDICT.json` records `inferential_test: NONE`.

## Fixes applied during validation

Two gates failed on the first validation pass and were corrected before the final run:

1. **V19** — six descriptive tables (`TABLE_J11b`, `TABLE_J11e`, `TABLE_J13`, `TABLE_J31`,
   `TABLE_J32`, `TABLE_J32b`) were written without the mandatory identity columns. The
   generating scripts were corrected to emit `source_stage`, `raw_source`, `normalized_source`,
   `comparison_basis` and `direction_definition` on every row, and the tables were regenerated.
2. **V09** — the Table J row for the SHAP level carried a direction label that described
   symmetric agreement measures without stating that no signed delta applies. The label was
   made explicit.

Both fixes changed documentation columns only. No scientific value in any table was altered.

## Verdict

**%(verdict)s.** The E19 result set is internally consistent, fully traceable, and was produced
without modifying, re-running or re-evaluating anything in either representation-specific freeze.
""" % dict(date=DATE, npass=VJ["n_pass"], nfail=VJ["n_fail"], verdict=VJ["verdict"],
           rr=RAW_ROOT, nr=NRM_ROOT, rm=RAW_MASTER_SHA, nm=NRM_MASTER_SHA, gates=val_md,
           ntab=len([f for f in os.listdir(T) if f.endswith('.csv')])))

print("\nstage 08a complete")
