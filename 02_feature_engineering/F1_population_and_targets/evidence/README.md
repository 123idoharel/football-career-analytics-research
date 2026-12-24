# Stage 1 — Construction and Validation of the Research Data Infrastructure

Everything in this directory was produced for Stage 1 of the approved feature-engineering programme.
The binding specification is
`research/academic_research/full_research/feature_engineering/FEATURE_ENGINEERING_REVIEW.md`
(**revision 10**). Nothing outside this directory was modified.

**This stage is data construction, not feature engineering.** No classical feature was constructed, no
MALMAS or LLM-Select process was run, no feature selection or model training took place and no paid
API was called. No trend, historical mean, volatility, development indicator, ability block,
normalisation or imputation appears anywhere in the saved datasets.

## What is here

```
scripts/      s01 .. s11   the construction chain, in order
data/_core/                the shared intermediate layers (295.6 MB)
data/classification_A/     8 datasets   |  data/classification_B/          8 datasets
data/market_value/         8 datasets   |  data/destination_performance/   8 datasets
reference/                 the split assignment, as CSV
validation/                v01 construction, v02 corrections, v03 source-level, v04 dataset inspection, + outputs
investigation/             the investigation scripts (i*, j*, k*, m*) and their saved evidence in out/
logs/                      one JSON log per script: every check, its observed and published value
manifests/                 datasets.csv, split_by_dataset.csv, fingerprints.json
STAGE_01_FINAL_STATUS.md   the authoritative final statement
STAGE_01_COLUMN_REGISTRY.csv      every column's role and whether it is a predictive input
STAGE_01_INPUT_SPECIFICATION.json what Stage 2 may read, per cell, and what is withheld with its reason
```

## The chain

| script | what it builds | output |
|---|---|---|
| `s01_source_spells.py` | the spell-level provenance layer: 1,290 in-scope exports, the identity rule and its 595 exceptions, the duplicate-spell rule | `s01_spells.parquet` 629,633 × 128 |
| `s02_player_seasons.py` | consolidation to the player-season, the eligibility screen, position resolution (backward-only career carry), depth and slots | `s02_player_seasons.parquet` 427,327 × 263 · `s02_depth.parquet` |
| `s03_valuations.py` | the resolved season-end valuation panel across **all** Combined Data, because target valuations are not restricted to the common scope | `s03_valuations.parquet` 471,138 × 12 |
| `s04_mv_observations.py` | market-value anchors and the three horizons, each attached independently | `s04_mv_observations.parquet` 261,828 × 38 |
| `s05_classification_a.py` | Version A on the frozen eight-league universe, original clock, original population | `s05_classA_observations.parquet` · `s05_classA_rs_panel.parquet` |
| `s06_club_history.py` | the club-season history across every export, so a transition is never invented across an unobserved club | `s06_club_seasons.parquet` 911,079 × 18 |
| `s07_destination.py` | the arrival population: spell ordering by evidenced time, gaps, Transfermarkt evidence, within-season dating, the U1 internal-movement exclusion | `s07_arrivals.parquet` 130,099 × 110 |
| `s08_classification_b.py` | the approved classification mechanism re-run per input depth; Version A reproduced as the control | `s08_classB_labels.parquet` |
| `s09_metric_panels.py` | the eight-league research-season panel and the in-scope spell panel | `s09_u8_rs_panel.parquet` · `s09_spell_panel.parquet` |
| `s10_assemble.py` | the 32 logical datasets | `data/<objective>/<POS>_<setting>.parquet` |
| `s11_split.py` | the 80/20 player-grouped Development/Test assignment, applied to all 32 | `s11_split.parquet` · `reference/split_assignment.csv` |

Run order is `s01 → s02 → s03 → s04`, `s05`, `s06 → s07`, `s08`, then `s09 → s10 → s11`, then
`investigation/i15_column_registry.py` and the four validation suites `validation/v01_validate.py`,
`validation/v02_validate_corrections.py`, `validation/v03_source_level.py` and
`validation/v04_dataset_inspection.py`.

## Reproducibility

Every script writes a JSON log holding each check with its observed value, its published reference
where one exists, and MATCH or DIFF. `manifests/fingerprints.json` carries the byte size and SHA-256 of
all 45 saved artifacts. The split is a pure function of the canonical player key and a recorded salt,
so it does not depend on row order or on a shuffle seed.

## Status

**Stage 1 is COMPLETE and FROZEN. 32 datasets, 372,761 rows, 200.2 MB. Four validation suites: 233
checks pass, none fail. No decision remains open and no genuine defect remains outstanding. All 32
datasets are ready for feature engineering.**

Destination performance stands at **92,902 observations and 47,375 players**; classification A at 2,101
players over four depths; classification B at 9,712 observations; market value at 261,743.

[`STAGE_01_FINAL_STATUS.md`](STAGE_01_FINAL_STATUS.md) is the authoritative final document. Beyond the
construction it carries four assessments: the representation of transfers between competitive levels,
whether the single/multi-season separation is still justified and whether unifying stays available, a
descriptive 720-minute counterfactual, and **Part V — the closing inspection of all 32 saved datasets,
written so Stage 2 can use them without reconstructing their meaning**.

**The frozen decisions:** the 900-minute destination threshold; separate single-season and multi-season
representations for all objectives; both career classification versions at all four input depths; the
32-dataset architecture and the player-grouped 80/20 split. None was changed.

Stage 2 reads two files: **`STAGE_01_INPUT_SPECIFICATION.json`** (per cell: the raw predictive inputs,
the known transfer context, the historical structure, their union, and everything withheld with its
reason) and **`STAGE_01_COLUMN_REGISTRY.csv`** (every column's role and both availability flags).

## Documents, in the order they were written

| document | what it is |
|---|---|
| `STAGE_01_REPORT.md` | the original construction report. Superseded for the destination figures |
| `STAGE_01_FINAL_RECONCILIATION.md` | the data-integrity review that raised U1–U5. Superseded for the destination figures |
| `STAGE_01_APPROVED_CORRECTIONS.md` | every approved correction and how it was implemented. Parts 11 and 12 hold the final construction rules |
| `STAGE_01_PLI_POSITION_RESOLUTION_NOTE.md` | U8 — how the Professional Level Index resolves positions, and why prediction needs a backward-only carry |
| **`STAGE_01_FINAL_STATUS.md`** | **the authoritative final statement: the construction, the three closing assessments, and Part V — the dataset-by-dataset inspection Stage 2 should read first** |
