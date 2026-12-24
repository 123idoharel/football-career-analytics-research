# E19 readiness and remaining boundaries

**E19 has not been executed.** This document states what the pre-registered
E19 comparison needs, what is now ready, and what is deliberately out of scope.

---

## 1. What E19 actually requires

Read from `COMPLETE_RESEARCH_PLAN.md` **§19.3 Pre-registered comparisons** and
**§19.4 Inferential treatment and the frozen interpretation rule** — not
assumed.

H3 is evidenced by the **two co-primary metrics of §14.1**: overall
position-stratified **Macro ROC AUC** and overall position-stratified
**Macro AP with its prevalence baseline**.

| level | compared | route | source stage | crosswalk needed | status |
|---|---|---|---|---|---|
| **CO-PRIMARY — matched cells** | all **64** `position × horizon × algorithm` cells, paired Δ on Macro ROC AUC and Macro AP | §14.2 | **E10** | **none** — identical metric names | **READY** 64/64 both sides |
| **CO-PRIMARY — overall horizon** | the **16** `horizon × algorithm` cells, paired Δ on position-stratified Macro ROC AUC and Macro AP with baseline | §14.3 routes 2, 3 | **E11** | 3 mappings (E11-05/06/07) | **READY** 16/16 both sides, 1:1 |
| Secondary — overall horizon | the same 16 cells on pooled Macro F1 | §14.3 route 1 | E11 | 1 mapping (E11-03) | **READY** 16/16, fan-out eliminated |
| Secondary — matched cells | the 64 cells on Precision, Recall, F1, per class and macro | §14.2 | **E10** | **none** | **READY** all 12 metric×class complete |
| Per position | the same comparison within each position, per horizon and algorithm | §14.2 | **E10** | **none** | **READY** |
| CV | mean ± SD per cell, with delta and sign | §14.2 | **E09** | **none** | **READY** identical key set, 15,456 keys |
| Selected features | Jaccard overlap, unique features, stability, family composition | — | feature sets | — | artefacts present both sides |
| Configurations | best hyperparameters and imbalance arm, with agreement rate | — | configurations | — | artefacts present both sides |
| SHAP | Top-3/Top-5 overlap, Spearman of rank percentiles, family contrasts | — | SHAP outputs | — | artefacts present both sides |
| Extreme errors | the two extreme-error sets, one-representation-only misclassifications | — | E16 outputs | — | artefacts present both sides |

**The most important readiness fact:** the co-primary **matched-cell**
comparison and the CV comparison run on **E09 and E10**, whose key sets are
byte-for-byte identical across the two representations (15,456 and 1,344 keys,
zero asymmetry). They need **no crosswalk at all**.

## 2. Which comparisons are safe, and on what basis

**Directly comparable, no transformation:**
the 64 matched cells on Macro ROC AUC and Macro AP (co-primary); the 64 matched
cells on Precision/Recall/F1 per class and macro (secondary); the per-position
comparison; CV mean ± SD. All from E09/E10, identical metric identities.

**Comparable after an explicitly justified deterministic rename:**
the 16 overall-horizon cells, via mappings **E11-05**, **E11-06**, **E11-07**
(co-primary) and **E11-03** (secondary pooled Macro F1). The transformation is
a pure name map — no recomputation, no aggregation, no filtering. All four are
verified 16/16 on both sides with **zero fan-out**.

**Requiring a methodological decision: none.** The pre-registered scope does
not consume E12, E13 or E17, so no aggregation or scope choice is forced.

**Must be excluded pending clarification: none.**

**Pre-registered comparisons lacking a comparable metric: none.**

## 3. Co-primary versus secondary — preserved

| | metrics | where |
|---|---|---|
| **Co-primary** | position-stratified Macro ROC AUC; position-stratified Macro AP **with its prevalence baseline** | 16 overall-horizon cells (route 13.2.2 / 13.2.3) and 64 matched cells (route 13.1) |
| **Secondary** | pooled Macro F1; Precision / Recall / F1 per class and macro | 16 overall-horizon cells (route 13.2.1) and 64 matched cells |
| **Descriptive** | CV mean ± SD, features, configurations, SHAP, extreme errors | per PLAN §19.3 |

Neither co-primary metric may be dropped or substituted after unblinding, and
the AP baseline is mandatory, not optional. Where the two co-primary metrics
disagree on direction, **that disagreement is the finding** and must be
reported as such (§19.4 item 8).

## 4. What this package does NOT do

- **It does not execute E19.** No delta, no paired comparison, no test.
- **It adds no inferential test.** §19.4 is explicit that the source study
  supports none for the representation comparison and that none is registered;
  §19.5 records the source's own ambiguity rather than repairing it. Nothing
  here changes that.
- **It does not narrow or expand the approved scope.** All 33 mappings are
  documented for the joint manuscript and for traceability. Only **4** feed a
  pre-registered comparison. Documenting the other 29 is *not* a licence to
  compare them across representations.
- **It does not merge the two result sets.** A shared canonical name means the
  two numbers answer the same question, never that they are equal.

## 5. Out of scope

**E12, E13 and E17 do not appear in the §19.3 comparison table.**

| stage | what it answers | why it is not an E19 comparison |
|---|---|---|
| E12 | algorithm ranking within a representation | a within-representation descriptive (PLAN §15) |
| E13 | H1 — does a longer horizon change performance | within-representation H1 evidence (PLAN §16.3); H3 compares representations, not horizons within one |
| E17 | Friedman/Nemenyi on **algorithms** | §19.4 and §19.5 forbid attributing inferential significance to a RAW-versus-adjusted difference; the published procedure tests algorithms, not representations |

**H2B** is outside the current E19 scope per the frozen spec's
`h2b.e19_relation` ("H2B is NOT an E19 input under the current protocol"). The
paired H2B comparison happens separately, after E19, from the two
`h2b_market_valuation/` directories. Including it in E19 would require an
approved protocol amendment.

## 6. Remaining boundaries and prerequisites

1. **§19.1 invariants** — the three cross-representation invariants and
   everything they imply were verified earlier: all **22** synchronisation
   hashes identical (5 E05 assignment hashes + 16 E03 cohort fingerprints,
   `FP_PACKAGE = 610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940`),
   the same train/test assignment (TRAIN 1,680 / TEST 421 over 2,101), the same
   outer folds and inner splits, the same K and SMOTE plans, the same seeds,
   grids, criteria and tie-breaks. The environment is **not** on that list and
   is disclosed, never matched.
2. **Both freezes are sealed.** RAW root `01075d51…60b4a5` (version 2);
   NORMALIZED root `5b236cb6…071e10f`. Both re-verified by this package.
3. **§19.6 prohibitions remain binding.** Neither researcher changes procedure
   based on the other's results; neither run is re-run, re-tuned or
   re-reported; no modelling step is needed to build the comparison.
4. **Table J and every joint-representation result stay unavailable** until
   E19 is actually run, as both `FROZEN.txt` files state.
5. **One documentation consequence to remember:** the H2B self-audit pins the
   version-1 root and will report a change if re-run. Expected; see
   `DUPLICATE_CORRECTION_PROVENANCE.md`.

## 7. Verdict

**E19_PREPARATION_READY.**

Every pre-registered E19 comparison has a genuinely comparable metric on both
sides, uniquely joinable under the full key. The co-primary matched-cell
comparison and the CV comparison need no crosswalk; the overall-horizon
co-primary and secondary comparisons need a four-entry name map that is
verified 1:1 with zero fan-out. No methodological decision is outstanding, and
nothing must be excluded.

To reproduce this verdict:

```
python -I validate_harmonization.py "<Final Data root>"
```

Read-only. It writes only `VALIDATION_RESULTS.txt` and `STAGE_COVERAGE.csv`,
into this directory.
