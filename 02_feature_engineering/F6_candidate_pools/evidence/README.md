# MALMAS outputs, staged for feature selection

Built 2026-12-22 by `implementation/export_for_selection.py`.
**Nothing under `../runs/` is modified by that script.** The original MALMAS
run directories remain exactly as the runs wrote them, including their own
`feature_provenance.csv`, logs, prompts, round checkpoints and `COMPLETE.json`.
This tree is a curated copy plus a re-derived provenance file.

## Layout

    outputs/
      REGISTRY.csv                 one row per exported cell -- start here
      malmas/<obj>/<POS>_<set>/    the MALMAS result for one cell
        features.parquet           identity columns + every materialised feature
        provenance.csv             ONE ROW PER MATERIALISED FEATURE
        defs/*.py                  the executable modules, as compiled and run
        manifest.json              configuration, budget, measured effective run
        candidates.csv             every candidate evaluated, accepted or not
        feature_identity.csv       name disambiguation and duplicate groups
        COMPLETE.json              per-artefact SHA-256 from the integrity check
      selection/<method>/<obj>/    EMPTY -- where selection writes its results

`<method>` is `llm_select`, `statistical` or `hybrid`. Selection results must
be written under `selection/`, never into `malmas/`, so the MALMAS output and
the selection output are never confused for one another.

### Short codes, and why

| code | objective | | code | setting |
|---|---|---|---|---|
| `cA` | classification_A | | `m` | multi (season panel) |
| `cB` | classification_B | | `s` | single (one season) |
| `mv` | market_value | | | |
| `dp` | destination_performance | | | |

The path is short because of MAX_PATH, not for brevity's sake: this project
sits 174 characters deep, leaving 86 beneath `stage_03_advanced/`. The natural
layout, `outputs/malmas/classification_A/DEF_multi/definitions/<module>.py`,
is 263 characters and the first attempt at it failed halfway through the copy.
`export_for_selection.py` now asserts the limit before copying. Full objective,
position and setting names are in `REGISTRY.csv`.

## features.parquet

Every row of the cell's **complete development population** -- not the
evaluation sample. Columns are the identity columns followed by the features.

**Identity columns are NOT features. Drop them before selection.**
`REGISTRY.csv` names them per cell in `identity_columns`, and the subset that
is unique per row in `join_keys`. They differ by cell, which is why they are
recorded rather than assumed:

| cells | join key | note |
|---|---|---|
| most | `obs_id` | the observation identifier, unique on its own |
| all 8 `cB` | `pid` + `depth` | these carry no `obs_id` at all |
| `cA/DEF_s` | `pid` | single-season, so `pid` is unique |

`pid` travels in every export whether or not it is part of the key, because it
is the column the player-grouped folds use. Reuse it to reproduce the same
grouping downstream.

## provenance.csv

One row per materialised feature, carrying: `feature`, `agent`, `round`,
`gain`, `interpretation` (the professional meaning), `formula`, `type`,
`source_columns` + `source_columns_basis`, `history_depth`,
`population_dependent`, `fitted_per_fold`, `cross_row_primitives`,
`min_slots_required`, `implementation` (the module in `defs/`), `entry_point`,
and the source/logic digests.

`provenance_source` says how each row was resolved, because the run's own file
did not cover every column:

| value | rows | meaning |
|---|---|---|
| `run_provenance` | 1,005 | from the run's `feature_provenance.csv` |
| `candidate_record` | 341 | materialised, but no `persisted` event was logged; recovered from `logs/candidates.jsonl` |
| `disambiguated_duplicate` | 43 | `unique_concat` renamed it (`x__agent32_a542ed78`); the record is filed under `original_name`, which this row carries |

0 of 1,389 are unresolved, and `interpretation`, `formula`, `gain`, `agent`,
`round` and `type` are populated for every one.

## What is here

| objective | cells | features | spend |
|---|---|---|---|
| classification_A | 8 of 8 | 427 | $1.1903 |
| classification_B | 8 of 8 | 432 | $1.2277 |
| market_value | 8 of 8 | 530 | $1.2188 |
| destination_performance | 0 of 8 | — | still running |

`destination_performance` is excluded until each of its cells passes the same
integrity check. Re-running `export_for_selection.py` adds them; it overwrites
only the cells it exports and leaves the rest alone.

## Reading a feature end to end

1. `REGISTRY.csv` -> the cell's directory, join keys and identity columns.
2. `provenance.csv` -> the feature's meaning, formula, agent, round and gain.
3. `defs/<implementation>` -> the exact code that produced it, as it ran.
4. `features.parquet` -> its values on the full development population.
