# RAW EXPERIMENT SUMMARY

**Representation:** RAW (unadjusted representation) · **Researcher:** Ido Harel

**Artefacts:** see `ARTEFACT_MANIFEST.csv`; the set membership is bound by `root_sha256` in `FROZEN.txt`.

## Hypothesis verdicts

| Hypothesis | Verdict | Evidence |
|---|---|---|
| **H1** — performance improves as more early-career information becomes available | `consistent evidence supporting H1` | `findings/H1_FINDINGS.md`, Table D2, Figures E2/E3 |
| **H2** — advanced professional indicators carry substantial explanatory value | `mixed evidence` | `findings/H2_FINDINGS.md`, Table G, Figure F |
| **H3** — the context-adjusted representation improves performance | **NOT YET EVALUABLE** | requires the NORMALIZED result set; E19 |

## What is in this result set

- 10 of the 11 PLAN §20 tables — every one except **Table J**, which is an E19 output.
- Every PLAN §20 figure group: E2 (3 panels), E3, F (12 panels), H2, I.
- The 64 per-cell sealed-test predictions and the 16 pooled horizon predictions.
- The complete SHAP package: 48 raw value arrays, importances, the explainer registry, both audits, both rank perspectives and the five family summaries.
- Feature-selection provenance, correlation decisions, checksums and cross-fold stability.
- Every configuration: final configs, fold winners, both fold layers, both inner split sets, the SMOTE plan and the split manifest.
- The full audit trail, including the write-once test evaluation log, AUDIT 09-A, ASSERT 10-A–D, the cross-position guard test, both SHAP audits, all four undefined-metric registers and every stage audit.
- `results_long.csv`: 17864 rows in the 16-column canonical schema that makes this set joinable with NORMALIZED at E19.

## What is NOT here, and why

**Table J and every joint-representation result.** H3 is a comparison between two frozen result sets. It cannot be computed, estimated or anticipated from RAW alone, and E19 is blocked until the NORMALIZED representation independently reaches E18.

## Where the methodological record lives

The limitations, provenance labels (A/B/C), the five documented paper-versus-code discrepancies, the football adaptations and the CV-versus-final-set bridge are specified in `COMPLETE_RESEARCH_PLAN.md` §2, §3, §3.1, §9.5, §19.5, §23 and §24, with the exact procedure in `EXECUTION_FROM_POOLS.md`. Those two documents are the companions to this result set; the manuscript is written from both together.

