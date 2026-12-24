# E19 VALIDATION REPORT

**Date:** 2026-10-20 · **Validator:** `scripts/validate_e19.py` (read-only)
**Result:** **20 PASS / 0 FAIL — VERDICT PASS**

---

## Integrity statement

| | |
|:---|:---|
| RAW freeze root, recomputed after E19 | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` |
| NORMALIZED freeze root, recomputed after E19 | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` |
| RAW artefacts re-verified | 249 / 249, 0 mismatches |
| NORMALIZED artefacts re-verified | 168 / 168, 0 mismatches |
| RAW article master SHA-256 | `4f35d636d0340ca8156e9aafb5f4cd839742abfde2f3b47bb79127e98e362320` (unchanged) |
| NORMALIZED article master SHA-256 | `9bc7b7843f769f44764cc73290ccd55e1657039ab04f1a55ed7c16516362991a` (unchanged) |
| E19 artefacts written inside either freeze | **0** |
| Sealed-TEST evaluations after the freeze | **0** (both write-once logs still hold exactly 64 entries) |
| H1 / H2 / H2B verdicts altered | **none** |

## Gate table

| Gate | What it checks | Verdict | Evidence |
|:---|:---|:---:|:---|
| V01 | RAW freeze root still equals the expected current root | PASS | 01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5 (249 artefacts) |
| V02 | NORMALIZED freeze root still equals the expected current root | PASS | 5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f (168 artefacts) |
| V03 | no source frozen file was modified by E19 | PASS | RAW 249/249 digests verified, NORMALIZED 168/168 digests verified, 0 mismatches |
| V04 | no E19 output was written into either freeze | PASS | 0 files matching *E19* or *TABLE_J* under either e18_freeze/results/ |
| V05 | all 64 matched cell pairs present for both co-primary metrics | PASS | {'average_precision': 64, 'roc_auc': 64}; no duplicate (dataset_id, algorithm) within a metric |
| V06 | all 16 overall-horizon pairs present for both co-primary metrics, the AP baseline and pooled Macro F1 | PASS | {'average_precision_baseline_strat': 16, 'average_precision_strat': 16, 'pooled_f1': 16, 'roc_auc_strat': 16} |
| V07 | no duplicate E19 scientific keys in the machine-readable comparison table | PASS | 1152 paired rows, 0 duplicate keys on comparison_level+canonical_metric_id+metric_route+dataset_id+position+horizon+algorithm+class |
| V08 | no mandatory pair is unmatched (every published comparison has both sides) | PASS | 0 rows with a missing RAW or NORMALIZED value |
| V09 | every published delta equals NORMALIZED minus RAW, and the direction is never reversed | PASS | 6 numeric tables re-derived to 1e-12; 10 distinct direction labels, 0 declaring a reversed or undeclared direction |
| V10 | AP baselines are carried wherever the protocol requires them | PASS | 16/16 overall-horizon AP comparisons carry both baselines and both lifts; baselines identical to 1e-9 in 16/16 (max |difference| 3.6e-13) |
| V11 | every Table J row points at an existing detail table | PASS | 61 Table J rows, 0 broken detail references |
| V12 | every figure exists and traces to an existing E19 table; no undocumented figure | PASS | 10 figures, 0 broken references, 0 undocumented files on disk |
| V13 | all 33 harmonization mappings still valid and the validator still reports 40 PASS / 0 FAIL | PASS | 33 mappings ({'E12': 12, 'E13': 8, 'E11': 7, 'E17': 6}), 25 exact / 8 transformed, pre-registered ['E11-03', 'E11-05', 'E11-06', 'E11-07'], validator 40 PASS / 0 FAIL |
| V14 | no H3 result is derived from an unmapped or semantically incompatible quantity | PASS | all compared quantities are either identical metric identities (E09/E10) or one of the four pre-registered crosswalk mappings; co-primary set = ['average_precision', 'average_precision_baseline_strat', 'average_precision_strat', 'roc_auc', 'roc_auc_strat'] |
| V15 | no TEST model re-evaluation occurred: both write-once logs still hold exactly 64 entries | PASS | RAW log 64 entries / 64 prediction files; NORMALIZED log 64 / 64; both logs are inside the verified manifests (V03), so any new evaluation would have broken the root |
| V16 | no existing H1 / H2 / H2B result was altered | PASS | the 6 frozen findings documents are inside the verified manifests (V03); the two h2b_market_valuation/ trees were read only - newest file there predates the first E19 script |
| V17 | the H3 label is one of the three pre-specified PLAN 19.4 strings and no inferential test was added | PASS | H3_LABEL = 'mixed / partial evidence'; inferential representation-level test: NONE |
| V18 | no representation-level p-value or confidence interval was invented | PASS | 0 forbidden columns across 46 E19 tables |
| V19 | every E19 table carries direction / route / source / basis metadata | PASS | 46 tables checked, 0 without any identity column |
| V20 | H2B is kept outside the E19 comparison and outside the H3 decision | PASS | 0 H2B tables inside tables/, 0 H2B rows in the E19 comparison table; the paired H2B comparison lives in supplementary/ and is labelled not part of the H3 decision rule |

## How the strongest gates work

**V03 — "no source frozen file was modified".** Not a timestamp check. Every one of the 417
frozen artefacts across the two arms is re-hashed and compared against its manifest entry, and
the two roots are then recomputed from the manifests with the project's
`path\0size\0sha256\n` convention. Any byte changed anywhere in either freeze would change a
digest, change the root, and fail V01/V02/V03 together.

**V09 — "the direction is never reversed".** For six numeric tables the validator re-derives
`normalized - raw` from the published RAW and NORMALIZED columns and asserts equality with the
published delta to 1e-12, then collects every distinct `direction_definition` label across all
46 tables and fails on any label declaring a reversed direction or declaring no direction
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

**PASS.** The E19 result set is internally consistent, fully traceable, and was produced
without modifying, re-running or re-evaluating anything in either representation-specific freeze.
