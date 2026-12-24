# Data in this repository

This repository publishes the complete research process. It does not republish the complete
underlying datasets.

> **All reported experiments and results were obtained using the complete research datasets.**
> Every results table, statistical test, sensitivity analysis, feature-selection inventory,
> figure and fitted model here is the unreduced output of the full research. Nothing was
> re-run, re-fitted or recomputed for this release.
>
> **The per-player input matrices are reduced to a small sample.** They carry real,
> unmodified observations for about 2% of players, so that a reader can see the actual values
> that went in and the actual features and targets that came out.

## Original data sources

Two external datasets underlie both studies. Neither is stored here.

| contents | repository | link |
|---|---|---|
| Professional performance data — per-player, per-season match metrics across leagues and seasons | `btgriff/Wyscout_Data` | https://github.com/btgriff/Wyscout_Data |
| Market value data, transfer history, injury history and supplementary player data — valuations over time, transfer records with fees, injury spells, appearances, club and competition tables | `davidcariboo/player-scores` | https://www.kaggle.com/datasets/davidcariboo/player-scores |

Reconstruction instructions are in [`00_source_data/README.md`](00_source_data/README.md); the
path constants to repoint are in [`PATHS.md`](PATHS.md).

Supporting material compiled by this project — final league positions reconstructed from
historical match results, and award and honour records from public encyclopaedic sources and
the governing bodies' own publications — is published in full with per-record provenance.

## What is published

**Complete, in full:**

- every research result, statistical analysis, sensitivity analysis and conclusion
- all feature-selection inventories, population statistics and comparative tables
- complete feature definitions, schemas and transformation code for every stage
- all 64 fitted models from the first paper
- both professional-level index score sets — 427,558 and 5,634 player-seasons
- all papers, methodology documents and implementation code

**Reduced to a real ~2% player sample** — the per-player feature matrices: enrichment,
classical feature engineering and selection, generated features, candidate pools, the two
selection arms, and the first paper's pool and modelling datasets. 448 files, 4,322,696 rows
reduced to about 88,000.

**Withheld** — six ingest panels in which 83–87% of columns are source performance
measurements reproduced directly. They are stage-1 products, not research findings, and
the published `s01`–`s09` code rebuilds them from the two sources above.

| file | rows |
|---|---:|
| `s01_spells.parquet` | 629,633 |
| `s02_player_seasons.parquet` | 427,327 |
| `s09_spell_panel.parquet` | 629,218 |
| `s09_u8_rs_panel.parquet` | 23,706 |
| `s05_classA_rs_panel.parquet` | 16,369 |
| PLI `SHORTLIST.csv` | 1,440 |

## How the sample was drawn

Once, at player level, and reused at every stage:

```
include player  <=>  sha256("pli-public-sample-v1|" + research_id) / 2^64  <  0.02
```

Drawing at player level keeps each sampled player's whole career history intact, which the
multi-season features require. Reusing one cohort everywhere means the **same players** can be
followed from enrichment through all three selection approaches, and it bounds total exposure
to the cohort rather than the sum of 448 independent samples.

**Values are real and unmodified.** A sampled row holds the same measurements, engineered
features and target values as the corresponding row of the full research dataset. Inputs,
features and outputs reconcile with each other, which is the point of including them.

| | |
|---|---:|
| Players appearing in any sampled file | 2,148 |
| Unique (player, season) observations | 8,865 |
| Including multi-season history slots | 14,361 |
| Share of the 427,327 ingested player-seasons | 2.07% (3.36% with history slots) |

## Identifiers

The external identifiers from both sources are removed throughout. Each player instead carries an
opaque `research_id`, consistent across every stage of both studies and the index research, so
observations remain traceable end to end. The mapping back to external identifiers is held
locally by the research team and is not published.

Precise dates of birth are removed; `age` is retained. Player names are retained.

## Two things to note when reading the data

**One column is coarsened.** In the four full-population index files, raw minutes played are
published as a band (`<450`, `450-899`, `900-1799`, `1800+`) rather than an exact count. These
files cover every player-season rather than the sample, and the band preserves the
reliability-weighting interpretation at that scale. Everywhere else, values are exact.

**Sampled files are not the basis of the results.** Statistics recomputed from a 2% sample will
not reproduce the reported figures, and are not expected to. To reproduce the research, obtain
the two sources and re-run the stage code in order.

## Audit trail

`_manifest.tsv` lists every published file with its size and whether it is complete or sampled.
`_build_log.json` records, for each file, the action taken, rows before and after, and the
identifier columns removed.
