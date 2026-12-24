# Stage 2 — Classical Feature Engineering — Destination Performance

Working directory for the classical branch of the destination-performance objective: predicting a
player's observed performance in the first season after a club-to-club transfer.

> ## ▶ START HERE
>
> 1. [`final/SPEC_FINAL.md`](final/SPEC_FINAL.md) — **the closed single-season stage**: the
>    approved 17 constructions with motivation, exact definitions, signed direct and partial
>    associations per target, the multi-output investigation, the role reading of the negative
>    associations, coverage and limitations, the excluded constructions and their evidence, and
>    the implementation, validation and reproduction instructions.
> 2. [`final/SPEC_FINAL_MULTI.md`](final/SPEC_FINAL_MULTI.md) — **the closed multi-season
>    (historical) stage**: **49 (GK) / 71 / 71 / 59 (FWD)** historical additions in four blocks,
>    aligned with the approved historical representations of the other two objectives. Seven
>    established economic constructions, **four** development operators over a 9–14 metric
>    inventory, two combined peaks, the three approved league-development constructions and the
>    three approved playing-time constructions. Records the finding that the multi-season
>    **average** is the strongest construction measured anywhere in the objective, the degenerate
>    `HC1` formula the review caught, and why `vs_mean_prior` was excluded.
>    [`eda/HISTORICAL_PROPOSAL_REVISED.md`](eda/HISTORICAL_PROPOSAL_REVISED.md) and
>    [`eda/HISTORICAL_PROPOSAL.md`](eda/HISTORICAL_PROPOSAL.md) are the two proposal rounds,
>    superseded by item 2 and retained as the record.
> 3. [`selection/METHODOLOGY.md`](selection/METHODOLOGY.md) — **the closed statistical feature
>    selection, and the authoritative methodology.** Absolute Spearman **or** bias-corrected
>    correlation ratio ≥ **0.100** on **any one** target, then Pearson redundancy at **|r| ≥
>    0.90**, categorical procedure unchanged: **998 candidates → 870 relevant → 791 selected**
>    (857 model-ready columns). Carries the complete sensitivity analysis over five aggregation
>    rules × four thresholds, the rationale for retaining the literature benchmark rather than
>    the market-value relaxation, and the finding that the correlation ratio admits **99**
>    historical features Spearman rejects.
>    [`selection/SELECTION_PROPOSAL.md`](selection/SELECTION_PROPOSAL.md) is the pre-approval
>    investigation, retained as the research record; it recommended 0.050 and was superseded by
>    approval at 0.100.
> 4. [`eda/REPORT.md`](eda/REPORT.md) — **the single-season EDA**. What the objective is
>    structurally, what persists across a transfer and what does not, the two competitive
>    environments, reliability, and the league-norm result.
> 5. [`eda/REVISED_INVENTORY.md`](eda/REVISED_INVENTORY.md),
>    [`eda/FINAL_PROPOSAL.md`](eda/FINAL_PROPOSAL.md),
>    [`eda/CONSOLIDATED_PROPOSAL.md`](eda/CONSOLIDATED_PROPOSAL.md) and
>    [`eda/PROPOSAL.md`](eda/PROPOSAL.md) — the round-four, round-three, round-two and round-one
>    inventories. Retained as the research record; superseded by item 1.
> 6. [`../../DESTINATION_TRANSFER_STRUCTURE.md`](../../DESTINATION_TRANSFER_STRUCTURE.md) — the
>    approved transfer-observation structure. Frozen; read-only for this stage.
> 7. [`../SHARED_RAW_INPUT_LAYER.md`](../SHARED_RAW_INPUT_LAYER.md) — the binding rules and the
>    candidate-input counts.

**Status: CLOSED — FEATURE ENGINEERING AND STATISTICAL FEATURE SELECTION.**
Both approved representations are implemented under `final/` and validated at **84 checks, 84
passing** (single-season) and **128 checks, 128 passing** (multi-season). Statistical feature
selection is frozen under `selection/` and validated at **127 checks, 127 passing**: 998
candidates → 870 relevant → **791 selected**, 857 model-ready columns. No model has been fitted
and the test split has not been read.

Four proposal rounds, then approval. Round one proposed 18 constructions (six approved: 1, 4, 7,
9, 16, 18). Round two measured 35 further economic, professional, composition and contextual
constructions and proposed eight (19–26). Round three recomputed proposal 5 under per-position
norms, settled the two pending constructions (22, 24) and reconsidered Goals+Assists (27) and
xG+xA (28). Round four rebuilt proposal 5 from the full player-season resource and re-read every
measured construction under a multi-output summary, reinstating six (29–34). **Approval closed
the stage at 17 constructions**, excluding 33 and 34.

Two historical rounds followed. Round one applied the market-value operators unchanged and found
them inverted here. The review corrected the metric inventory against the other objectives and
caught a **degenerate `HC1`**. Approval closed the historical stage at four operators per metric,
excluding `vs_mean_prior` and block E.

**Single-season vector, post-engineering and pre-selection: GK 46 · DEF 109 · MID 112 · FWD 107.**
**Multi-season vector: GK 95 · DEF 180 · MID 183 · FWD 166** (46/109/112/107 single-season +
49/71/71/59 historical). The two settings are **disjoint row sets**: `single` holds the transfers
with one observed source season, `multi` those with two to five.

## What the objective is

One row is **one observed club-to-club transfer**: a source player-season (the last before the
move) paired with a destination player-season (the first after it). The prediction cutoff is
`transfer_cutoff`.

| position | candidate inputs | professional metrics | targets | development rows |
|---|---:|---:|---:|---:|
| GK | 35 | 21 | 6 | 1,150 |
| DEF | 86 | 71 | 10 | 5,807 |
| MID | 86 | 71 | 10 | 4,546 |
| FWD | 83 | 68 | 10 | 4,507 |

**The property that defines it:** every one of the 36 targets is the destination-season value of
a metric that also exists, under exactly the same name, as a source-side input. The task is
*predict the same quantity in a different competitive environment*, and the reference predictor
every proposal is judged against is the **same-metric persistence** — median Spearman **0.5298**,
range 0.1313 to 0.7827.

## The five findings that drive the proposal

1. **Persistence is strong but uneven, and the pattern is professional.** Style and volume
   metrics travel with the player (FWD `Dribbles per 90` 0.78, DEF `Aerial duels per 90` 0.74);
   team outcomes do not (GK `Shots against per 90` 0.13, `Conceded goals per 90` 0.145).
2. **League tier is preserved across a transfer (ρ 0.71–0.75); club tier is not (ρ −0.02 to
   +0.07).** The standing of the club a player joins is close to genuinely new information.
3. **The environment effect is signed by metric family.** 28 of 36 metrics are suppressed by
   moving up a division and inflated by moving down; the eight exceptions are all
   defensive-workload or goals-against metrics.
4. **Playing time moderates persistence on 35 of 36 (position, target) pairs** — and the single
   exception, GK `Conceded goals per 90`, gets *worse* with more minutes, because the extra
   observations are of the team rather than the player.
5. **Rescaling a metric by a league norm destroys information; the destination norm as a separate
   feature carries it.** The intuitive construction is the wrong one, and only measurement
   separates them.

## Reproduction

```bash
E="eda"
python -X utf8 -W ignore -I $E/scripts/d01_inventory.py      # inputs, targets, structure
python -X utf8 -W ignore -I $E/scripts/d02_environment.py    # the environment change
python -X utf8 -W ignore -I $E/scripts/d03_structure.py      # reliability, collinearity, norms
python -X utf8 -W ignore -I $E/scripts/d04_constructions.py  # association of each construction
python -X utf8 -W ignore -I $E/scripts/d05_context.py        # context, economics, age
python -X utf8 -W ignore -I $E/scripts/d06_position.py       # cross-metric and position tests
python -X utf8 -W ignore -I $E/scripts/d07_document.py       # REPORT.md and PROPOSAL.md
python -X utf8 -W ignore -I $E/scripts/d08_round2.py         # 35 round-two constructions
python -X utf8 -W ignore -I $E/scripts/d09_consolidated.py   # CONSOLIDATED_PROPOSAL.md
python -X utf8 -W ignore -I $E/scripts/d10_norm_bypos.py     # proposal 5, per-position norms
python -X utf8 -W ignore -I $E/scripts/d10b_norm_variants.py # the three norm variants
python -X utf8 -W ignore -I $E/scripts/d11_final.py          # FINAL_PROPOSAL.md
python -X utf8 -W ignore -I $E/scripts/d12_norm_panel.py     # proposal 5 from the panel
python -X utf8 -W ignore -I $E/scripts/d12b_norm_combined.py # proposal 5, four-tier estimator
python -X utf8 -W ignore -I $E/scripts/d13_multioutput.py    # the multi-output summary
python -X utf8 -W ignore -I $E/scripts/d14_revised.py        # REVISED_INVENTORY.md

# the historical investigation (the two proposal rounds)
python -X utf8 -W ignore -I $E/scripts/h01_historical.py     # the four operators, as inherited
python -X utf8 -W ignore -I $E/scripts/h02_levels.py         # level forms vs difference forms
python -X utf8 -W ignore -I $E/scripts/h03_beyond_level.py   # what adds beyond the level
python -X utf8 -W ignore -I $E/scripts/h04_profiles.py       # multi-output + temporal check
python -X utf8 -W ignore -I $E/scripts/h05_fee_and_best.py   # career fee record, best tier ever
python -X utf8 -W ignore -I $E/scripts/h06_proposal.py       # HISTORICAL_PROPOSAL.md (round 1)
python -X utf8 -W ignore -I $E/scripts/h07_metric_screen.py  # metric screen, HC1 degeneracy, HA2
python -X utf8 -W ignore -I $E/scripts/h08_operators.py      # five operators x the inventory, HA8
python -X utf8 -W ignore -I $E/scripts/h09_revised.py        # HISTORICAL_PROPOSAL_REVISED.md

# the closed implementation -- single-season, then multi-season
F="final"
python -X utf8 -W ignore -I $F/scripts/b01_build.py          # DP_<POS>_single.parquet + registry
python -X utf8 -W ignore -I $F/scripts/b02_validate.py       # VALIDATION.txt -- 84 checks
python -X utf8 -W ignore -I $F/scripts/b03_document.py       # SPEC_FINAL.md + decisions record
python -X utf8 -W ignore -I $F/scripts/b04_build_multi.py    # DP_<POS>_multi.parquet + registry
python -X utf8 -W ignore -I $F/scripts/b05_validate_multi.py # VALIDATION_MULTI.txt -- 128 checks
python -X utf8 -W ignore -I $F/scripts/b06_document_multi.py # SPEC_FINAL_MULTI.md

# statistical feature selection -- CLOSED
S="selection"
python -X utf8 -W ignore -I $S/scripts/s01_measures.py       # the two approved relevance measures
python -X utf8 -W ignore -I $S/scripts/s02_sensitivity.py    # aggregation rules x thresholds
python -X utf8 -W ignore -I $S/scripts/s03_proposal.py       # SELECTION_PROPOSAL.md (record)
python -X utf8 -W ignore -I $S/scripts/s04_select.py         # apply and freeze the selection
python -X utf8 -W ignore -I $S/scripts/s05_validate_selection.py  # 127 checks
python -X utf8 -W ignore -I $S/scripts/s06_methodology.py    # METHODOLOGY.md
```

`d07`, `d09`, `d11`, `d14`, `h06`, `b03` and `b06` read every figure from `eda/out/*.csv` and
`final/`; no number in any document is typed in.
`eda/scripts/_dp.py` is the shared loader — it takes inputs from
`enriched/INPUT_SPECIFICATION.json`, never from `df.columns`, and asserts the target ↔
source-metric pairing rather than assuming it.

## Layout

```
destination_performance/
├── README.md               this file
├── final/                  THE CLOSED FEATURE-ENGINEERING STAGE
│   ├── SPEC_FINAL.md             single-season: the research-ready specification
│   ├── SPEC_FINAL_MULTI.md       multi-season: the research-ready specification
│   ├── VALIDATION.txt            84 checks, 84 passing
│   ├── VALIDATION_MULTI.txt      128 checks, 128 passing
│   ├── BUILD_SUMMARY.csv         rows, splits and dimensions per position
│   ├── BUILD_SUMMARY_MULTI.csv   the same, multi-season
│   ├── BUILD_LOG.txt             the build transcript
│   ├── BUILD_LOG_MULTI.txt       the multi-season build transcript
│   ├── data/                     DP_<POS>_single.parquet · DP_<POS>_multi.parquet
│   ├── registry/                 FEATURE_REGISTRY{,_MULTI}.csv — every column's provenance
│   ├── inputs/                   <POS>_{single,multi}_inputs.txt — the candidate input lists
│   ├── decisions/                CONSTRUCTION_DECISIONS.csv — 17 approved, 17 excluded
│   ├── evidence/                 norm_tier_provenance.csv
│   └── scripts/                  _feat · _hist definitions · b01 … b06
├── selection/              THE CLOSED SELECTION STAGE
│   ├── METHODOLOGY.md            AUTHORITATIVE — the adopted rule and its justification
│   ├── SELECTION_PROPOSAL.md     the pre-approval investigation, retained as the record
│   ├── SELECTION_VALIDATION.txt  127 checks, 127 passing
│   ├── data/                     DPSEL_<POS>_<setting>.parquet — the final selected datasets
│   ├── selected/                 feature lists · registry · summary · encoding · pooling
│   ├── evidence/                 measurements · sensitivity · relevance · redundancy decisions
│   └── scripts/                  s01 measures · s02 sensitivity · s03 proposal ·
│                                 s04 select · s05 validate · s06 methodology
└── eda/
    ├── HISTORICAL_PROPOSAL_REVISED.md  historical round two, superseded by SPEC_FINAL_MULTI.md
    ├── HISTORICAL_PROPOSAL.md    historical round one, superseded
    ├── REVISED_INVENTORY.md      round four: the inventory approval acted on
    ├── REPORT.md                 the single-season EDA
    ├── FINAL_PROPOSAL.md         round three: 13 constructions
    ├── CONSOLIDATED_PROPOSAL.md  round two: 6 approved + proposal 5 + 19-26
    ├── PROPOSAL.md               round one: 18 proposals + 6 rejections
    ├── scripts/                  _dp loader · d01 … d14 · h01 … h09
    └── out/                      one CSV per measurement, plus each script's own log
```

## The one caveat that governs approval

`club_tier_d` is **retrospective**: the Club Tier averaging window is centred on the observed
season and *includes* it, so on the destination side it contains the very season being predicted.
Its association with a destination outcome is therefore partly contemporaneous — and it is the
strongest single association measured anywhere in this EDA (GK `Shots against per 90`, ρ 0.40).
The shared raw-input layer flags precisely this limitation. **Proposal 4 should not be approved
without a temporal review.** `tier_d` is unaffected.
