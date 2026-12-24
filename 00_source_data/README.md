# Source data

The two external datasets both studies are built from are **not stored in this repository**.
This directory holds their source links, the reference tables this project constructed, and the
instructions needed to rebuild the research datasets from the originals.

## The two sources

### 1. Professional performance data

Repository `btgriff/Wyscout_Data` — **https://github.com/btgriff/Wyscout_Data**

Per-player, per-season performance metrics — passing, duels, defensive actions, attacking
output, physical and positional measures — across the leagues and seasons in scope. Supplied as
one CSV per league-season.

This is the source of the performance measurements that enter the enriched layer, and through
it every performance-derived feature in both studies.

### 2. Market value data, transfer history, injury history and supplementary player data

Dataset `davidcariboo/player-scores` — **https://www.kaggle.com/datasets/davidcariboo/player-scores**

Player valuations over time, transfer records with fees, injury spells, appearances, and club
and competition reference tables. Updated periodically by its publisher.

This is the source of the market-value trajectories, transfer histories and injury records, and
of the club and competition identity used to resolve spells.

## How the sources relate to the research datasets

```
  professional performance data            market value / transfers / injuries
                 |                                            |
                 +---------------------+----------------------+
                                       |
                            F1  population and targets
                            identity resolution, spells, player-seasons,
                            valuations, class labels, development/test split
                                       |
                            F2  enriched layer v3
                            the single authoritative input to all
                            feature engineering, plus the club tier resource
                                       |
          +----------------------------+----------------------------+
          |                            |                            |
   F3/F4 classical          F5-F7 generated + LLM          F8 hybrid selection
   engineering and          feature generation and
   selection                selection
          |                            |                            |
          +----------------------------+----------------------------+
                                       |
                            F9  final vectors and comparison

  The first paper (01_) builds its own population, representation, targets and split
  from the same two sources, independently of the stages above.

  The professional level index (03_) scores players from the enriched layer and the
  reference tables in this directory.
```

## Rebuilding the research datasets

1. Obtain both datasets from the links above.
2. Repoint the path constants — see [`../PATHS.md`](../PATHS.md).
3. Run the stage implementations in order, starting with
   `../02_feature_engineering/F1_population_and_targets/implementation/`. The ingest panels
   that are not published here are rebuilt at this step, and every later stage reads from them.

Both sources continue to be updated, so a snapshot taken later will not reproduce the row
counts reported in the papers exactly. The frozen results in this repository are the
reference.

## What is in this directory

| | |
|---|---|
| `reference/` | reference tables constructed by this project — leagues in scope, season windows, identity exceptions, metric sets |
| this README | source links, the pipeline relationship, and rebuild instructions |

`reference/` is a live dependency, not background material: stage F1 reads `leagues.csv`,
`season_windows.csv` and `identity_exceptions.csv` directly. Changing them changes the
population of the full research.

## A note on coverage

League coverage is strongly asymmetric — close to complete in the top tier and considerably
sparser in the lowest tiers in scope. Any cross-league measure built from this material
inherits that asymmetry. It is reported in the index research rather than smoothed over.

## Data included elsewhere in the repository

See [`../DATA_SAMPLING.md`](../DATA_SAMPLING.md) for what is published complete, what is
published as a real ~2% player sample, and what is withheld.
