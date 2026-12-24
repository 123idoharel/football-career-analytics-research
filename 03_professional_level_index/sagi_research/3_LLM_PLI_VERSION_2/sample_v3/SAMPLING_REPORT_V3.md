# Revised evaluation sample, version 3 (proposal)

Built 2026-12-24. **Waiting for approval. No model was run, no API call was made, and version 2 was not changed.** Market value steers this selection but is never given to either model.

## 1. Size

| dataset | player-seasons | players |
|---|---|---|
| Main sample | 5,117 | 5,117 |
| Four-season players (inside the main sample) | 1,262 | 1,262 |
| Their extra history seasons | 3,786 | 1,262 |
| Ballon d'Or | 280 | 135 |
| **Total to score, duplicates merged** | 9,141 | 5,205 |

42 player-seasons belong to more than one dataset and are scored once.

Compared with version 2: 3,682 of 4,597 players stay (7 of them with a different main season) and 1,435 are new. 715 players without a value were replaced by comparable players with one (99% same age group, 97% within one season, 90% same playing-time band; always same position and tier). 200 players worth EUR 500K-2.5M in tiers 1-4 were removed to make room.

## 2. Checks

- PASS: No duplicate player-season
- PASS: Each player appears once in the main sample
- PASS: Market value coverage is 95-97%
- PASS: Four consecutive seasons, one position group, for every four-season player
- PASS: No development player in the main or history data
- PASS: First-study players only above EUR 50M, or goalkeepers above EUR 5M
- PASS: All rows eligible
- PASS: All 131 leagues represented
- PASS: No league above 25% of its tier
- PASS: Both weights sum to their populations
- PASS: All matched Ballon d'Or player-seasons included

## 3. Market value

Known value: 95.2% of the main sample. Above EUR 5M: 861 players. EUR 500K-2.5M: 761 players (14.9%).

| range | population % | version 2 main | version 3 main | version 3 % | weighted % | history | Ballon d'Or | all to score |
|---|---|---|---|---|---|---|---|---|
| <=100K | 13.18 | 497 | 803 | 15.7 | 13.18 | 248 | 0 | 1,051 |
| 100-250K | 22.56 | 882 | 1,135 | 22.2 | 22.57 | 681 | 0 | 1,816 |
| 250-500K | 18.24 | 861 | 1,003 | 19.6 | 18.24 | 768 | 0 | 1,771 |
| 500K-1M | 10.33 | 572 | 456 | 8.9 | 10.33 | 514 | 0 | 970 |
| 1-2.5M | 6.25 | 382 | 305 | 6.0 | 6.25 | 361 | 0 | 666 |
| 2.5-5M | 3.11 | 216 | 307 | 6.0 | 3.1 | 203 | 1 | 511 |
| 5-10M | 1.75 | 111 | 300 | 5.9 | 1.74 | 162 | 5 | 467 |
| 10-25M | 1.36 | 84 | 300 | 5.9 | 1.36 | 166 | 23 | 487 |
| 25-50M | 0.48 | 24 | 162 | 3.2 | 0.48 | 80 | 60 | 295 |
| 50-100M | 0.16 | 5 | 83 | 1.6 | 0.15 | 41 | 130 | 238 |
| >100M | 0.02 | 1 | 16 | 0.3 | 0.02 | 9 | 61 | 69 |
| missing | 22.57 | 962 | 247 | 4.8 | 22.57 | 553 | 0 | 800 |

How precise can results be within one range?

| range | players | 95% margin of a correlation of 0.5 |
|---|---|---|
| <=100K | 803 | ±0.06 |
| 100-250K | 1,135 | ±0.05 |
| 250-500K | 1,003 | ±0.05 |
| 500K-1M | 456 | ±0.07 |
| 1-2.5M | 305 | ±0.09 |
| 2.5-5M | 307 | ±0.09 |
| 5-10M | 300 | ±0.09 |
| 10-25M | 300 | ±0.09 |
| 25-50M | 162 | ±0.12 |
| 50-100M | 83 | ±0.17 |
| >100M | 16 | ±0.43 |

By position:

| range | GK | DEF | MID | FWD |
|---|---|---|---|---|
| <=100K | 263 | 191 | 172 | 177 |
| 100-250K | 275 | 301 | 288 | 271 |
| 250-500K | 208 | 253 | 277 | 265 |
| 500K-1M | 96 | 131 | 107 | 122 |
| 1-2.5M | 63 | 81 | 82 | 79 |
| 2.5-5M | 35 | 92 | 89 | 91 |
| 5-10M | 40 | 87 | 87 | 86 |
| 10-25M | 35 | 89 | 88 | 88 |
| 25-50M | 14 | 45 | 63 | 40 |
| 50-100M | 2 | 16 | 40 | 25 |
| >100M | 0 | 0 | 6 | 10 |
| missing | 72 | 57 | 58 | 60 |

By tier:

| range | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| <=100K | 0 | 17 | 13 | 30 | 79 | 146 | 191 | 327 |
| 100-250K | 6 | 43 | 89 | 117 | 197 | 243 | 266 | 174 |
| 250-500K | 25 | 145 | 189 | 198 | 212 | 137 | 84 | 13 |
| 500K-1M | 29 | 113 | 123 | 93 | 63 | 30 | 4 | 1 |
| 1-2.5M | 74 | 74 | 101 | 34 | 19 | 3 | 0 | 0 |
| 2.5-5M | 104 | 80 | 56 | 52 | 10 | 5 | 0 | 0 |
| 5-10M | 151 | 63 | 32 | 43 | 5 | 6 | 0 | 0 |
| 10-25M | 213 | 45 | 19 | 18 | 1 | 4 | 0 | 0 |
| 25-50M | 143 | 15 | 0 | 4 | 0 | 0 | 0 | 0 |
| 50-100M | 82 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| >100M | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing | 2 | 14 | 12 | 12 | 27 | 40 | 55 | 85 |

Known value by tier:

|  | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| with value % | 99.8 | 97.7 | 98.1 | 98.0 | 95.6 | 93.5 | 90.8 | 85.8 |

Where the players come from:

| range | calibration | first study | untouched evaluation |
|---|---|---|---|
| <=100K | 82 | 0 | 721 |
| 100-250K | 85 | 0 | 1,050 |
| 250-500K | 121 | 0 | 882 |
| 500K-1M | 58 | 0 | 398 |
| 1-2.5M | 45 | 0 | 260 |
| 2.5-5M | 34 | 0 | 273 |
| 5-10M | 130 | 23 | 147 |
| 10-25M | 196 | 18 | 86 |
| 25-50M | 125 | 13 | 24 |
| 50-100M | 43 | 32 | 8 |
| >100M | 4 | 9 | 3 |
| missing | 17 | 0 | 230 |

## 4. Other distributions

### Position

| position | population % | version 2 main | version 3 main | version 3 % | weighted % | history | Ballon d'Or | all to score |
|---|---|---|---|---|---|---|---|---|
| GK | 7.9 | 1,056 | 1,103 | 21.6 | 7.9 | 801 | 20 | 1,922 |
| DEF | 37.61 | 1,200 | 1,343 | 26.2 | 37.61 | 1,017 | 42 | 2,399 |
| MID | 29.41 | 1,176 | 1,357 | 26.5 | 29.41 | 996 | 83 | 2,422 |
| FWD | 25.08 | 1,165 | 1,314 | 25.7 | 25.08 | 972 | 135 | 2,398 |

### Tier

| tier | population % | version 2 main | version 3 main | version 3 % | weighted % | history | Ballon d'Or | all to score |
|---|---|---|---|---|---|---|---|---|
| 1 | 4.8 | 471 | 845 | 16.5 | 4.8 | 451 | 267 | 1,523 |
| 2 | 6.02 | 571 | 610 | 11.9 | 6.02 | 321 | 10 | 939 |
| 3 | 7.05 | 600 | 634 | 12.4 | 7.05 | 364 | 1 | 999 |
| 4 | 13.88 | 556 | 601 | 11.7 | 13.88 | 588 | 2 | 1,191 |
| 5 | 12.94 | 599 | 613 | 12.0 | 12.94 | 526 | 0 | 1,139 |
| 6 | 21.55 | 600 | 614 | 12.0 | 21.55 | 622 | 0 | 1,236 |
| 7 | 19.4 | 600 | 600 | 11.7 | 19.4 | 525 | 0 | 1,125 |
| 8 | 14.36 | 600 | 600 | 11.7 | 14.36 | 389 | 0 | 989 |

### Season

| season | population % | version 2 main | version 3 main | version 3 % | weighted % | history | Ballon d'Or | all to score |
|---|---|---|---|---|---|---|---|---|
| 2015 | 4.97 | 314 | 327 | 6.4 | 4.97 | 124 | 23 | 472 |
| 2016 | 6.79 | 315 | 317 | 6.2 | 6.79 | 263 | 27 | 601 |
| 2017 | 7.79 | 350 | 389 | 7.6 | 7.79 | 415 | 25 | 824 |
| 2018 | 8.23 | 372 | 414 | 8.1 | 8.23 | 443 | 28 | 882 |
| 2019 | 8.93 | 402 | 450 | 8.8 | 8.93 | 467 | 0 | 917 |
| 2020 | 9.55 | 428 | 480 | 9.4 | 9.55 | 481 | 28 | 986 |
| 2021 | 10.7 | 482 | 526 | 10.3 | 10.7 | 514 | 30 | 1,066 |
| 2022 | 10.88 | 489 | 526 | 10.3 | 10.88 | 532 | 30 | 1,083 |
| 2023 | 10.76 | 483 | 541 | 10.6 | 10.76 | 366 | 29 | 931 |
| 2024 | 10.7 | 481 | 557 | 10.9 | 10.7 | 181 | 30 | 764 |
| 2025 | 10.7 | 481 | 590 | 11.5 | 10.7 | 0 | 30 | 615 |

### Age group

| age group | population % | version 2 main | version 3 main | version 3 % | weighted % | history | Ballon d'Or | all to score |
|---|---|---|---|---|---|---|---|---|
| 1 youngest | 16.39 | 987 | 1,107 | 21.6 | 16.39 | 764 | 26 | 1,895 |
| 2 | 32.1 | 1,276 | 1,476 | 28.8 | 32.1 | 1,433 | 80 | 2,968 |
| 3 | 28.33 | 1,202 | 1,374 | 26.9 | 28.33 | 1,051 | 95 | 2,507 |
| 4 oldest | 23.19 | 1,132 | 1,160 | 22.7 | 23.19 | 538 | 79 | 1,771 |

### Exposure band

| exposure band | population % | version 2 main | version 3 main | version 3 % | weighted % | history | Ballon d'Or | all to score |
|---|---|---|---|---|---|---|---|---|
| 1800-2700 | 28.62 | 1,274 | 1,499 | 29.3 | 28.62 | 1,236 | 104 | 2,821 |
| 2700+ | 13.54 | 676 | 884 | 17.3 | 13.54 | 968 | 159 | 1,989 |
| 450-900 | 20.84 | 989 | 985 | 19.2 | 20.84 | 442 | 0 | 1,427 |
| 900-1800 | 37.0 | 1,658 | 1,749 | 34.2 | 37.0 | 1,140 | 17 | 2,904 |

### Position x tier

|  | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GK | 115 | 128 | 152 | 109 | 149 | 150 | 150 | 150 |
| DEF | 258 | 160 | 160 | 161 | 151 | 153 | 150 | 150 |
| MID | 251 | 161 | 161 | 170 | 158 | 156 | 150 | 150 |
| FWD | 221 | 161 | 161 | 161 | 155 | 155 | 150 | 150 |

### Position x age

|  | 1 youngest | 2 | 3 | 4 oldest |
|---|---|---|---|---|
| GK | 263 | 323 | 287 | 230 |
| DEF | 283 | 377 | 358 | 325 |
| MID | 286 | 393 | 368 | 310 |
| FWD | 275 | 383 | 361 | 295 |

### Four-season players: position x tier

|  | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GK | 58 | 40 | 41 | 17 | 38 | 27 | 25 | 21 |
| DEF | 62 | 43 | 40 | 41 | 39 | 38 | 38 | 38 |
| MID | 55 | 44 | 40 | 41 | 38 | 38 | 38 | 38 |
| FWD | 50 | 43 | 39 | 40 | 38 | 38 | 38 | 38 |

### Four-season players: range (main season)

|  | <=100K | 100-250K | 250-500K | 500K-1M | 1-2.5M | 2.5-5M | 5-10M | 10-25M | 25-50M | 50-100M | >100M | missing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| players | 84 | 241 | 236 | 171 | 120 | 85 | 73 | 57 | 37 | 28 | 9 | 121 |

## 5. Weights and interpretation

The sample deliberately contains too many expensive players and too few without a value. Each main-sample row therefore has two weights, adjusted repeatedly until the sample matches the population on value range, value by position and tier, season, position by tier, age, playing time, number of seasons per player, and four-season eligibility. Extreme weights are limited to 15 times the median.

- `weight_all`: represents every eligible player-season, including those without a value. Effective size 1,769.
- `weight_valued`: represents only player-seasons with a known value. Effective size 2,509.
- History seasons and Ballon d'Or rows have no weight. Ballon d'Or stays a separate analysis.

| question | use |
|---|---|
| Overall agreement between the two indices, average scores | `weight_all` |
| Any relation with market value, over all ranges | `weight_valued` |
| Results inside one value range | report by range; weights change little |
| Unweighted overall results | describe this sample only; never the population. Report next to the weighted result, labelled |

Confidence intervals should come from resampling players with their weights. See `BIAS_CHECK.md` for a test of the weights.

Largest remaining differences from the population, in standard deviations (`weight_valued` is compared with valued players):

| position | measure | unweighted | weight_all | weight_valued |
|---|---|---|---|---|
| MID | Accurate passes, % | 0.17 | 0.049 | 0.03 |
| DEF | Accurate passes, % | 0.161 | -0.016 | -0.059 |
| MID | Minutes played | 0.145 | 0.011 | 0.011 |
| DEF | PAdj Interceptions | 0.024 | 0.125 | 0.046 |
| FWD | Minutes played | 0.115 | -0.022 | -0.003 |
| FWD | Touches in box per 90 | 0.051 | -0.05 | -0.105 |
| FWD | xG per 90 | 0.041 | -0.078 | -0.1 |
| DEF | Minutes played | 0.09 | 0.022 | 0.004 |

## 6. Compromises

1. **943 calibration players** are in the main sample (320 in version 2). They set the anchors of the classical 0-100 scale. This cannot change rankings inside a position. Repeat the main results without them.
2. **95 players were already in the first study:** all with a season above EUR 50M, plus goalkeepers above EUR 5M. Unused players ran out there. All are flagged; repeat the results without them.
3. **Above EUR 100M there are only 16 players.** That is every suitable player outside the development group. It is enough to describe, not for statistics; merge with EUR 50-100M. EUR 25-50M has 162, below the target of 200, for the same reason.
4. **Tier 1 grew**, because expensive players are there. Value and tier are therefore mixed: above EUR 25M almost everyone is in tier 1.
5. **Missing values are thin:** 247 players now stand for 22.6% of the population, so `weight_all` results are less precise than in version 2.
6. **Players with a value are not a random part of each tier.** Weights correct the characteristics listed above, not unknown ones.
7. **Market value is no longer independent of who was sampled.** Unweighted correlations with market value will be too high and must not be headline results.
8. **Values up to EUR 500K rose from 48.7% to 57.5% of the main sample.** Players without a value are mostly in low tiers, so their comparable replacements are cheap. The reduction is in EUR 500K-2.5M (20.8% to 14.9%).
9. **Four-season players** rose from 1,134 to 1,262 and keep the same share.

## 7. Cost and time (estimates)

| item | calls | with caching | without caching |
|---|---|---|---|
| Five calls per player-season | 45,705 | $6.42 | $10.79 |
| Optional recognition question | 9,141 | $0.96 | $0.96 |
| **Total** | 54,846 | $7.38 | $11.75 |

Based on measured cost per call. Time: likely 15-50 minutes, about 2 hours if batches run one after another, 24 hours at most per batch.

## 8. Files

Same layout as version 2: `BY_SEASON/PLAYERS_<year>.xlsx`, `MAIN_SAMPLE.csv`, `LONGITUDINAL_SAMPLE.csv`, `BALLON_DOR_SAMPLE.csv`, `ALL_PLAYER_SEASONS.csv`, `SCORING_KEYS_NO_NAMES.csv`. Only the last one may be used to select rows for the LLM. Reproduce with `python pli/build_evaluation_sample_v3.py`.