# Career Classification — the shared raw input layer (for the advanced branch)

> **SUPERSEDED by [`SHARED_RAW_INPUT_LAYER.md`](SHARED_RAW_INPUT_LAYER.md)**, which covers all
> three objectives and points at the shared `enriched/` layer that both branches now consume.


**The career-classification raw information base was approved and closed on 2026-12-19. The
advanced branch consumes the same layer under identical input rules.**

This file is a pointer. The specification itself is not duplicated here, so the two branches cannot
drift.

## Where everything is

| what | path |
|---|---|
| **the 16 datasets** | `stage_01_data_construction/enriched_v1_career_classification/data/<family>/<POS>_<setting>.parquet` |
| **the candidate input lists** | `…/enriched_v1_career_classification/INPUT_SPECIFICATION_v1.json` |
| **every column with its role** | `…/enriched_v1_career_classification/FIELD_ROLE_REGISTRY_v1.csv` |
| **how to consume it** | `…/enriched_v1_career_classification/README.md` |
| **the approved specification** | `stage_02_classical/career_classification/AUTHORITATIVE_FINAL_SPECIFICATION.md` |
| **why fields were excluded** | `stage_02_classical/career_classification/RAW_INPUT_QUALITY_REVIEW.md` |
| **row structures** | `stage_02_classical/career_classification/specification/FINAL_ROW_STRUCTURES.md` |

`families = {classification_A, classification_B}`, `POS = {GK, DEF, MID, FWD}`,
`setting = {single, multi}`.

## The rules that bind both branches identically

1. **Take the candidate inputs from `INPUT_SPECIFICATION_v1.json`, never from `df.columns`.** The
   files also contain availability indicators, structured sources, reference keys, structural
   metadata and the excluded fields. Only `predictive_input` columns may be direct model inputs.
2. **The single-season setting carries no career history.** No `tm_prior_*` column exists in any
   single-season file, and none may be added.
3. **The professional metric sets are fixed**: GK 21 · DEF 71 · MID 71 · FWD 68.
4. **Read `split`; never re-derive it.** Both versions share one split group, keyed on `pid`.
5. **Multi has a fixed five-slot schema.** Slots past a row's `depth` are null by construction —
   structural absence, not missing information. Do not impute them.
6. **`passport_country` and `pos_list` must be parsed** before use and may never enter a model in
   their stored string form.
7. **`comp` and `club` are reference keys** — no commitment to encoding them has been made.

## Approved raw candidate counts

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | 32 | 74 | 110 | 182 |
| DEF | 83 | 176 | 263 | 437 |
| MID | 83 | 176 | 263 | 437 |
| FWD | 80 | 170 | 254 | 422 |

## Excluded from the candidate set

`weight` · `birth_country` · `inj_games_missed` · `tm_prior_paid_sale` · `tm_identity_present` ·
`contract_expires` · `on_loan`. Each reason is measured and recorded in
`FIELD_ROLE_REGISTRY_v1.csv` (`excluded_reason`) and argued in `RAW_INPUT_QUALITY_REVIEW.md`. The
most consequential: **`inj_games_missed` is computed from the resolved end of the injury**, so
8.27% of its non-zero rows read information the prediction cutoff does not have.

## Scope

This approval covers **career classification only**. The market-value and destination-performance
objectives are unchanged and still read the frozen Stage 1 datasets and
`STAGE_01_INPUT_SPECIFICATION.json`.
