# Stage 2 — Classical Feature Engineering — Career Classification

**Status: CLOSED 2026-12-22.** Raw-information preparation, EDA, feature construction, the
historical extension and statistical feature selection are complete, approved, frozen and verified.
Nothing downstream has begun: no model is trained, no LLM-Select run, no MALMAS selection performed.

> ## ▶ START HERE: [`RESEARCH_RECORD.md`](RESEARCH_RECORD.md)
>
> The complete account of the research — the chain from the raw information base to the final
> selected representations, every methodological decision with the evidence behind it, the rejected
> alternatives, the limitations, and the commands that reproduce all of it.

## The four authoritative documents

| what it settles | document |
|---|---|
| the approved **raw information base** | [`AUTHORITATIVE_FINAL_SPECIFICATION.md`](AUTHORITATIVE_FINAL_SPECIFICATION.md) |
| the **single-season** feature representation — 15 engineered definitions | [`eda_single_season/SPEC_SINGLE_SEASON.md`](eda_single_season/SPEC_SINGLE_SEASON.md) |
| the **multi-season** representation and its implementation | [`historical/SPEC_HISTORICAL.md`](historical/SPEC_HISTORICAL.md) |
| the **statistical selection methodology** | [`feature_selection/PROPOSAL.md`](feature_selection/PROPOSAL.md) |

Closure report for the selection: [`feature_selection/final/REPORT.md`](feature_selection/final/REPORT.md).
Binding specification above all of it: [`../../FEATURE_ENGINEERING_REVIEW.md`](../../FEATURE_ENGINEERING_REVIEW.md)
(revision 10).

## The result

| | |
|---|---|
| **candidate representations** | single GK 36 · DEF 95 · MID 95 · FWD 95 — multi GK 68 · DEF 151 · MID 153 · FWD 153 |
| **final selected** | **1,692 candidate variables → 925 relevant → 796 selected (47.0%) = 838 feature columns** |
| **the 16 final datasets** | `feature_selection/final/data/` — all rows of all splits, selection fitted on development rows only |
| **validation** | raw base 147 · historical 314 · methodology 172 · frozen selection 79 · research record 81 — **0 failed, anywhere** |

## Directory map

```
career_classification/
├── RESEARCH_RECORD.md            ← the end-to-end account; read this first
├── AUTHORITATIVE_FINAL_SPECIFICATION.md   the approved raw base
├── RAW_INPUT_QUALITY_REVIEW.md            field-by-field coverage and reliability verdicts
├── RAW_INPUT_SPECIFICATION.md             the two settings as rules  (field counts superseded)
├── RAW_INFORMATION_BASE_AND_PRINCIPLES.md the inherited principles   (partly superseded)
├── PRELIMINARY_METHODOLOGY_INVESTIGATION.md  the preliminary study's method, from its code
├── evidence/        p01..p12 preparatory probes · p13 record integrity
├── specification/   FINAL_FIELDS_*.csv (7,176 rows), row structures, approved metric sets
├── eda_single_season/   Parts I–V: 58 scripts · 201 evidence files · 27 figures · 9 documents
├── historical/          the multi-season build: h01..h05 · 16 datasets · 314 checks
└── feature_selection/   s01..s21 · PROPOSAL.md · final/ (the frozen selection)
```

## Settled, and not to be reopened

- The **RAW representation** is the foundation; the RAW-versus-NORMALIZED experiment is not repeated.
- The **single/multi separation** is final; no unified-representation experiment.
- The **approved metric sets** (GK 21 · DEF 71 · MID 71 · FWD 68) are unchanged and verified preserved.
- **No raw metric was dropped** during construction — removal belongs to the selection stage.
- The **15 engineered single-season definitions** and the historical blocks A–E are approved as
  implemented.
- The **selection thresholds** (η² ≥ 0.0085 · |ρ| ≥ 0.085 · max|δ| ≥ 0.12495, pass 2 of 3) are
  approved; no further threshold investigation is requested.

## Next

The market-value objective: [`../market_value/`](../market_value/). It reads the same shared raw
infrastructure and reuses this directory's **research approach**, not its conclusions — the features
that separate career classes are not necessarily the features that explain future market-value
development, and every construction is reconsidered against the new target.
