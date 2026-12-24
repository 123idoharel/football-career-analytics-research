# Phase 1 report — 2026-12-18

Age: 3 missing/implausible values replaced by season - birth year; 767 left unknown
Scoreable population: 427,558 player-seasons, 111,935 players

## 1. Eligible leagues
- leagues.csv `screened_player_seasons` vs rebuild: 0 mismatches
- leagues.csv `screened_players` vs rebuild: 0 mismatches
- leagues.csv `seasons` vs rebuild: 0 mismatches
- 131 competitions written, 131 pass all three screens; 79 countries

## 2. Partitions (§8.4, tier-1 GK fix: option 1)
- evaluation share raised above 20% for: T1 GK -> 39.9%, T2 GK -> 23.9%, T3 GK -> 22.3%
- players: development 67,073 (59.9%), calibration 22,324 (19.9%), evaluation 22,538 (20.1%)
- tightest evaluation cells (available / required): T1 GK 175/113 = 1.55x, T3 GK 181/113 = 1.60x, T2 GK 182/113 = 1.61x, T1 FWD 394/150 = 2.63x
- T1 GK in evaluation partition: 175 players (required 113; would be ~85 without the fix)

## 3. Percentiles (§6.5)
- pooling level of player-seasons: cell 413,455 (96.70%), adjacent_seasons 13,933 (3.26%), full_history 170 (0.04%)

## 4. Cross-sectional core (§8.1)
- **core**: 4,500 rows, 4,500 distinct players
  - by position: {'FWD': 1200, 'MID': 1200, 'DEF': 1200, 'GK': 900}
  - by tier: {1: 563, 2: 563, 3: 563, 4: 562, 5: 562, 6: 562, 7: 562, 8: 563}
  - by season (floor 250): {2015: 258, 2016: 322, 2017: 356, 2018: 377, 2019: 402, 2020: 424, 2021: 462, 2022: 480, 2023: 473, 2024: 475, 2025: 471}
  - largest single-league share of a tier: 22.7% (cap 25%)
  - weighted sample vs population, largest |SMD| over core indicators, minutes, age: -0.073 (GK Minutes played)
  - weights sum to 427,558 (population 427,558)

## 5. Longitudinal supplement (§8.2)
- core players with a run of >= 4 consecutive eligible seasons through their core season: 2,731
  - candidates by position x first-season tier (min cell): 24
- trajectories selected: 300; by position {'GK': 75, 'DEF': 75, 'MID': 75, 'FWD': 75}
  - by first-season tier: {1: 38, 2: 38, 3: 38, 4: 38, 5: 37, 6: 37, 7: 37, 8: 37}
  - by pattern: {'declining': 79, 'improving': 79, 'stable': 71, 'variable': 71}
  - with a league change: 157 / without: 143
  - by career stage: {'26-29': 81, '22-25': 80, '30+': 70, '<=21': 69}
  - window length: mean 4.78, total player-seasons 1,434 (1,134 beyond the core seasons)

## 6. Development-partition samples (§6.7, §10.1)
- **configuration-development set**: 1,200 rows, 1,200 distinct players
  - by position: {'FWD': 320, 'MID': 320, 'DEF': 320, 'GK': 240}
  - by tier: {1: 150, 2: 150, 3: 150, 4: 150, 5: 150, 6: 150, 7: 150, 8: 150}
  - by season (floor 67): {2015: 81, 2016: 83, 2017: 96, 2018: 95, 2019: 112, 2020: 109, 2021: 122, 2022: 126, 2023: 134, 2024: 121, 2025: 121}
  - largest single-league share of a tier: 23.3% (cap 25%)
  - weighted sample vs population, largest |SMD| over core indicators, minutes, age: -0.144 (FWD xG per 90)
  - weights sum to 427,558 (population 427,558)
- **pilot set**: 400 rows, 400 distinct players
  - by position: {'DEF': 107, 'MID': 107, 'FWD': 106, 'GK': 80}
  - by tier: {1: 52, 2: 52, 3: 51, 4: 49, 5: 49, 6: 49, 7: 49, 8: 49}
  - by season (floor 22): {2015: 26, 2016: 24, 2017: 25, 2018: 40, 2019: 36, 2020: 43, 2021: 39, 2022: 34, 2023: 45, 2024: 45, 2025: 43}
  - largest single-league share of a tier: 25.0% (cap 25%)
  - weighted sample vs population, largest |SMD| over core indicators, minutes, age: +0.227 (GK Prevented goals per 90)
  - weights sum to 427,558 (population 427,558)

## 7. Separation checks
- PASS — every evaluation-sample player is in the evaluation partition
- PASS — every development sample player is in the development partition
- PASS — configuration-development and pilot sets share no player
- PASS — core sample has one season per player
- PASS — evaluation sample rows are unique (pid, season)
- PASS — every partition player is in the scoreable population
- evaluation sample total: 5,634 observations (4,500 core + 1,134 trajectory), 4,500 players

## 8. Hashes
- partition assignment SHA-256: `465fb6493463f4c9b5c57bc2f42d4574f62a3735d106e72e1cfad12a60e0e64f`
- POPULATION.parquet: `9e0a4b1968fbe529…`
- ELIGIBLE_LEAGUES.csv: `7e8291b8e4a7e657…`
- PARTITIONS.parquet: `eee8fddcbc77dc16…`
- PERCENTILES.parquet: `91b787b0fbda5eac…`
- SAMPLE.parquet: `53d909dfcbbbdd9c…`
- DEV_SAMPLES.parquet: `43b1d05b2fa88144…`