# E19 - RAW versus NORMALIZED representation comparison (H3)

**Stage:** E19, the final experimental stage of the study.
**Executed:** 2026-10-20. **Status:** executed, validated and sealed.
**Direction convention, fixed once and used everywhere:** `DELTA = NORMALIZED - RAW`.
A positive delta means the NORMALIZED (context-adjusted) representation is higher; a negative
delta means the RAW (unadjusted) representation is higher.

**H3 result (PLAN 19.4 pre-specified label):** `mixed / partial evidence`

---

## What this directory is

E19 is a **read-only paired comparison of two already-frozen result sets**. The two arms are
the same 2,101 players, the same labels, the same split, the same folds, the same four
algorithms and the same metric definitions, run over two different *representations* of the
same input features:

| arm | representation | frozen result set | freeze root (SHA-256) | artefacts |
|:---|:---|:---|:---|---:|
| RAW | unadjusted per-90 / percentage Wyscout statistics | `research/academic_research/04_raw_E11_E18/e18_freeze/results/` | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` | 249 |
| NORMALIZED | the same statistics context-adjusted against a league-season reference | `sagi_pool/SAGI_NORMALIZED_E10_E18/e18_freeze/results/` | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` | 168 |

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
| `PRE_E19_GATE_REPORT.md` | the 40 mandatory pre-execution gates (38 PASS / 0 FAIL / 2 NOTE) |
| `E19_VALIDATION_REPORT.md` | the 20 post-execution validation gates (20 PASS / 0 FAIL) |

## Directory map

```
E19_RAW_VS_NORMALIZED/
  README.md                     this file
  E19_ARTICLE_MASTER.md         the self-contained H3 master document
  E19_METHODS.md                methodology
  E19_FINDINGS.md               narrative findings
  PRE_E19_GATE_REPORT.md        mandatory pre-execution gates
  E19_VALIDATION_REPORT.md      post-execution validation
  tables/                       46 machine-readable comparison tables, incl. TABLE_J
  data/                         the long-form paired comparison table and the player-level transitions
  figures/                      10 figures, each traceable to a named table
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
