# Example requests (draft)

Eight development players, none in the new evaluation sample. The user message is complete; the system prompt is in `01_REVISED_SYSTEM_PROMPT.md`. **Nothing was sent.**

## Goalkeeper, tier 3

````text
## Player-season to assess
- Positional group: Goalkeeper
- Main role: goalkeeper
- Share of appearances by role: goalkeeper 100%
- Age: 26
- Competition: Scottish Premiership, season 2021
- Competitive tier: 3 of 8
- Minutes: 3659; matches: 38; minutes per match: 96.29
- Percentile reference: 985 regular goalkeeper player-seasons, tier 3

### Primary
| metric | value | percentile |
|---|---|---|
| Save rate, % | 68.06 | 33 |
| Prevented goals per 90 | -0.2 | 14 |

### Secondary
| metric | value | percentile |
|---|---|---|
| Exits per 90 | 0.79 | 6 |
| Aerial duels won, % | 100 | few |
| Accurate passes, % | 72.8 | 2 |
| Accurate short / medium passes, % | 95.86 | 14 |
| Accurate long passes, % | 65.93 | 55 |

### Context
| metric | value | percentile |
|---|---|---|
| Conceded goals per 90 (reversed) | 1.5 | 21 |
| xG against per 90 | 1.3 | 64 |
| Clean sheet rate | 0.21 | 32 |
| Shots against per 90 | 4.7 | 79 |
| Aerial duels per 90 | 0.12 | 3 |
| Passes per 90 | 17.64 | 51 |
| Short / medium passes per 90 | 4.16 | 3 |
| Long passes per 90 | 13.43 | 99 |
| Forward passes per 90 | 14.32 | 89 |
| Vertical passes per 90 | 3.2 | 13 |
| Accurate vertical passes, % | 96.92 | 45 |
| Average long pass length, m | 51.72 | 69 |
| Successful defensive actions per 90 | 1.35 | 31 |
````

## Centre-back, tier 2

````text
## Player-season to assess
- Positional group: Defender
- Main role: centre-back
- Share of appearances by role: centre-back 89%, other positions 11%
- Age: 28
- Competition: Primeira Liga, season 2022
- Competitive tier: 2 of 8
- Minutes: 1973; matches: 21; minutes per match: 93.95
- Percentile reference: 4,940 regular defender player-seasons, tier 2

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| Accurate passes, % | 89.87 | 90 | 82 |
| Progressive passes per 90 | 5.93 | 13 | 14 |
| PAdj Interceptions | 8.14 | 85 | 79 |
| Defensive duels won, % | 67 | 66 | 43 |
| Aerial duels won, % | 54.88 | 52 | 35 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Accurate long passes, % | 37.5 | 4 | 2 |
| Accurate forward passes, % | 81.54 | 89 | 82 |
| Accurate progressive passes, % | 66.15 | 23 | 27 |
| Passes to final third per 90 | 3.65 | 18 | 17 |
| Accurate passes to final third, % | 70 | 68 | 70 |
| Progressive runs per 90 | 0.23 | 11 | 21 |
| PAdj Sliding tackles | 0.12 | 11 | 10 |
| Fouls per 90 (reversed) | 0.87 | 60 | 54 |
| Shots blocked per 90 | 0.87 | 95 | 90 |
| Successful defensive actions per 90 | 9.12 | 42 | 42 |
| Yellow cards per 90 (reversed) | 0.23 | 29 | 31 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0 | 23 | 21 |
| Non-penalty goals per 90 | 0 | 23 | 21 |
| Head goals per 90 | 0 | 37 | 30 |
| xG per 90 | 0.03 | 36 | 27 |
| Shots per 90 | 0.41 | 50 | 58 |
| Shots on target, % | 0 | few | few |
| Goal conversion, % | 0 | few | few |
| Touches in box per 90 | 0.46 | 28 | 34 |
| xA per 90 | 0.04 | 58 | 92 |
| Assists per 90 | 0.05 | 65 | 87 |
| Key passes per 90 | 0.09 | 43 | 77 |
| Shot assists per 90 | 0.18 | 39 | 74 |
| Second assists per 90 | 0 | 30 | 35 |
| Third assists per 90 | 0 | 33 | 35 |
| Smart passes per 90 | 0 | 8 | 13 |
| Accurate smart passes, % | n/a | n/a | n/a |
| Through passes per 90 | 0.09 | 6 | 8 |
| Accurate through passes, % | 0 | few | few |
| Deep completions per 90 | 0.23 | 38 | 63 |
| Passes to penalty area per 90 | 0.18 | 4 | 8 |
| Accurate passes to penalty area, % | 0 | few | few |
| Crosses per 90 | 0 | 4 | 7 |
| Accurate crosses, % | n/a | n/a | n/a |
| Crosses from left flank per 90 | 0 | 17 | 23 |
| Accurate crosses from left flank, % | n/a | n/a | n/a |
| Crosses from right flank per 90 | 0 | 15 | 18 |
| Accurate crosses from right flank, % | n/a | n/a | n/a |
| Crosses to goalie box per 90 | 0 | 18 | 33 |
| Deep completed crosses per 90 | 0 | 9 | 18 |
| Passes per 90 | 40.1 | 58 | 47 |
| Short / medium passes per 90 | 37.18 | 71 | 59 |
| Accurate short / medium passes, % | 93.99 | 90 | 81 |
| Long passes per 90 | 2.92 | 12 | 4 |
| Forward passes per 90 | 14.83 | 43 | 26 |
| Back passes per 90 | 1.46 | 4 | 7 |
| Accurate back passes, % | 100 | 99 | 97 |
| Vertical passes per 90 | 20.39 | 84 | 70 |
| Accurate vertical passes, % | 95.97 | 84 | 68 |
| Average pass length, m | 19.73 | 32 | 15 |
| Average long pass length, m | 32.88 | 26 | 14 |
| Received passes per 90 | 26.87 | 55 | 51 |
| Received long passes per 90 | 0.23 | 14 | 26 |
| Accelerations per 90 | 0.05 | 17 | 30 |
| Dribbles per 90 | 0.36 | 25 | 47 |
| Successful dribbles, % | 87.5 | few | few |
| Duels per 90 | 11.54 | 10 | 16 |
| Duels won, % | 61.26 | 76 | 55 |
| Defensive duels per 90 | 4.56 | 13 | 22 |
| Offensive duels per 90 | 1.23 | 24 | 45 |
| Offensive duels won, % | 55.56 | ~85 | ~74 |
| Aerial duels per 90 | 3.74 | 54 | 28 |
| Fouls suffered per 90 | 0.18 | 3 | 4 |
| Successful attacking actions per 90 | 0.32 | 14 | 26 |
| Interceptions per 90 | 5.98 | 81 | 73 |
| Sliding tackles per 90 | 0.09 | 11 | 10 |
````

## Wing-back, tier 6

````text
## Player-season to assess
- Positional group: Defender
- Main role: wing-back
- Share of appearances by role: wing-back 79%, other positions 21%
- Age: 21
- Competition: K League 2, season 2025
- Competitive tier: 6 of 8
- Minutes: 2772; matches: 30; minutes per match: 92.4
- Percentile reference: 17,063 regular defender player-seasons, tier 6

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| xA per 90 | 0.09 | 84 | 50 |
| Key passes per 90 | 0.26 | 72 | 28 |
| Accurate crosses, % | 42.19 | 84 | 88 |
| Progressive passes per 90 | 6.43 | 19 | 35 |
| Progressive runs per 90 | 2.95 | 98 | 93 |
| PAdj Interceptions | 3.97 | 3 | 14 |
| Defensive duels won, % | 58.03 | 16 | 39 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Touches in box per 90 | 1.36 | 91 | 62 |
| Assists per 90 | 0.06 | 73 | 42 |
| Shot assists per 90 | 0.78 | 83 | 48 |
| Deep completions per 90 | 0.78 | 93 | 76 |
| Passes to penalty area per 90 | 2.24 | 68 | 22 |
| Accurate passes to penalty area, % | 52.17 | 85 | 82 |
| Accurate passes, % | 76.55 | 32 | 72 |
| Accurate progressive passes, % | 64.65 | 21 | 18 |
| Accelerations per 90 | 0.49 | 72 | 42 |
| Dribbles per 90 | 4.58 | 97 | 83 |
| Successful dribbles, % | 59.57 | 61 | 68 |
| Aerial duels won, % | 18.52 | ~1 | ~1 |
| Fouls per 90 (reversed) | 1.07 | 47 | 50 |
| Successful defensive actions per 90 | 7.27 | 10 | 28 |
| Yellow cards per 90 (reversed) | 0.29 | 18 | 13 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.03 | 51 | 37 |
| Non-penalty goals per 90 | 0.03 | 54 | 39 |
| Head goals per 90 | 0 | 38 | 43 |
| xG per 90 | 0.05 | 58 | 41 |
| Shots per 90 | 0.84 | 87 | 60 |
| Shots on target, % | 15.38 | ~2 | ~2 |
| Goal conversion, % | 3.85 | ~22 | ~19 |
| Second assists per 90 | 0.03 | 69 | 55 |
| Third assists per 90 | 0 | 35 | 31 |
| Smart passes per 90 | 0.19 | 63 | 46 |
| Accurate smart passes, % | 66.67 | few | few |
| Through passes per 90 | 0.29 | 35 | 31 |
| Accurate through passes, % | 44.44 | few | few |
| Crosses per 90 | 2.08 | 68 | 19 |
| Crosses from left flank per 90 | 1.17 | 78 | 52 |
| Accurate crosses from left flank, % | 38.89 | 73 | 76 |
| Crosses from right flank per 90 | 0.91 | 75 | 45 |
| Accurate crosses from right flank, % | 46.43 | ~93 | ~93 |
| Crosses to goalie box per 90 | 0.13 | 59 | 10 |
| Deep completed crosses per 90 | 0.71 | 70 | 24 |
| Passes per 90 | 29.77 | 21 | 38 |
| Short / medium passes per 90 | 25 | 30 | 53 |
| Accurate short / medium passes, % | 81.3 | 13 | 37 |
| Long passes per 90 | 2.79 | 5 | 22 |
| Accurate long passes, % | 59.3 | 86 | 93 |
| Forward passes per 90 | 9.74 | 6 | 32 |
| Accurate forward passes, % | 60.67 | 10 | 33 |
| Back passes per 90 | 7.86 | 96 | 86 |
| Accurate back passes, % | 97.52 | 90 | 96 |
| Vertical passes per 90 | 8.05 | 14 | 28 |
| Accurate vertical passes, % | 79.84 | 28 | 80 |
| Average pass length, m | 18.91 | 14 | 34 |
| Average long pass length, m | 29.2 | 11 | 32 |
| Received passes per 90 | 20.65 | 36 | 44 |
| Received long passes per 90 | 1.1 | 62 | 14 |
| Passes to final third per 90 | 3.54 | 14 | 32 |
| Accurate passes to final third, % | 61.47 | 45 | 54 |
| PAdj Sliding tackles | 0.43 | 42 | 50 |
| Duels per 90 | 17.76 | 67 | 50 |
| Duels won, % | 48.26 | 8 | 35 |
| Defensive duels per 90 | 6.27 | 45 | 42 |
| Offensive duels per 90 | 8.8 | 97 | 83 |
| Offensive duels won, % | 47.97 | 54 | 67 |
| Aerial duels per 90 | 0.88 | 1 | 3 |
| Fouls suffered per 90 | 0.97 | 66 | 46 |
| Successful attacking actions per 90 | 3.86 | 94 | 74 |
| Interceptions per 90 | 3.28 | 6 | 25 |
| Sliding tackles per 90 | 0.36 | 48 | 56 |
| Shots blocked per 90 | 0.13 | 15 | 46 |
````

## Defensive midfielder, tier 7

````text
## Player-season to assess
- Positional group: Midfielder
- Main role: defensive midfielder
- Share of appearances by role: defensive midfielder 56%, central midfielder 18%, other positions 26%
- Age: 26
- Competition: League Two, season 2025
- Competitive tier: 7 of 8
- Minutes: 2257; matches: 32; minutes per match: 70.53
- Percentile reference: 10,994 regular midfielder player-seasons, tier 7

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| Accurate passes, % | 75.72 | 25 | 9 |
| Progressive passes per 90 | 5.42 | 39 | 17 |
| Passes to final third per 90 | 5.02 | 37 | 15 |
| PAdj Interceptions | 8.27 | 94 | 86 |
| Defensive duels won, % | 66.49 | 91 | 87 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| xA per 90 | 0.01 | 8 | 18 |
| Key passes per 90 | 0.12 | 28 | 49 |
| Accurate long passes, % | 52.83 | 52 | 47 |
| Accurate forward passes, % | 58.91 | 12 | 5 |
| Received passes per 90 | 11.01 | 2 | 1 |
| Accurate progressive passes, % | 62.5 | 9 | 9 |
| Accurate passes to final third, % | 67.46 | 48 | 42 |
| Progressive runs per 90 | 0.04 | 1 | 2 |
| PAdj Sliding tackles | 0.47 | 42 | 30 |
| Aerial duels won, % | 53.37 | 80 | 63 |
| Fouls per 90 (reversed) | 1.32 | 55 | 64 |
| Shots blocked per 90 | 0.56 | 97 | 93 |
| Successful defensive actions per 90 | 11.05 | 88 | 73 |
| Yellow cards per 90 (reversed) | 0.2 | 49 | 61 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0 | 13 | 22 |
| Non-penalty goals per 90 | 0 | 15 | 25 |
| Head goals per 90 | 0 | 41 | 43 |
| xG per 90 | 0.05 | 31 | 56 |
| Shots per 90 | 0.6 | 20 | 38 |
| Shots on target, % | 26.67 | ~22 | ~42 |
| Goal conversion, % | 0 | ~3 | ~4 |
| Touches in box per 90 | 1 | 51 | 85 |
| Assists per 90 | 0.04 | 41 | 58 |
| Shot assists per 90 | 0.24 | 9 | 21 |
| Second assists per 90 | 0.04 | 56 | 63 |
| Third assists per 90 | 0.08 | 89 | 89 |
| Smart passes per 90 | 0.04 | 8 | 12 |
| Accurate smart passes, % | 0 | few | few |
| Through passes per 90 | 0.28 | 16 | 18 |
| Accurate through passes, % | 0 | few | few |
| Deep completions per 90 | 0.44 | 30 | 51 |
| Passes to penalty area per 90 | 0.84 | 12 | 25 |
| Accurate passes to penalty area, % | 33.33 | ~7 | ~10 |
| Crosses per 90 | 0.4 | 21 | 45 |
| Accurate crosses, % | 20 | ~6 | ~4 |
| Crosses from left flank per 90 | 0.16 | 31 | 55 |
| Accurate crosses from left flank, % | 25 | few | few |
| Crosses from right flank per 90 | 0.24 | 28 | 47 |
| Accurate crosses from right flank, % | 16.67 | few | few |
| Crosses to goalie box per 90 | 0 | 12 | 21 |
| Deep completed crosses per 90 | 0.04 | 8 | 17 |
| Passes per 90 | 26.44 | 17 | 3 |
| Short / medium passes per 90 | 21.85 | 15 | 3 |
| Accurate short / medium passes, % | 81.02 | 21 | 7 |
| Long passes per 90 | 4.23 | 63 | 42 |
| Forward passes per 90 | 10.97 | 43 | 15 |
| Back passes per 90 | 3.39 | 8 | 12 |
| Accurate back passes, % | 96.47 | 85 | 76 |
| Vertical passes per 90 | 8.21 | 18 | 3 |
| Accurate vertical passes, % | 85.92 | 49 | 18 |
| Average pass length, m | 18.62 | 47 | 30 |
| Average long pass length, m | 30.24 | 40 | 24 |
| Received long passes per 90 | 0.16 | 10 | 22 |
| Accelerations per 90 | 0 | 4 | 8 |
| Dribbles per 90 | 0.28 | 2 | 4 |
| Successful dribbles, % | 42.86 | few | few |
| Duels per 90 | 21.29 | 66 | 76 |
| Duels won, % | 53.75 | 83 | 61 |
| Defensive duels per 90 | 7.62 | 69 | 53 |
| Offensive duels per 90 | 3.11 | 14 | 28 |
| Offensive duels won, % | 42.31 | 47 | 32 |
| Aerial duels per 90 | 6.5 | 96 | 96 |
| Fouls suffered per 90 | 1.32 | 52 | 62 |
| Successful attacking actions per 90 | 0.36 | 2 | 4 |
| Interceptions per 90 | 5.66 | 93 | 82 |
| Sliding tackles per 90 | 0.32 | 39 | 28 |
````

## Attacking midfielder, tier 4

````text
## Player-season to assess
- Positional group: Midfielder
- Main role: attacking midfielder
- Share of appearances by role: attacking midfielder 85%, centre-forward 14%
- Age: 29
- Competition: Eliteserien, season 2019
- Competitive tier: 4 of 8
- Minutes: 1813; matches: 25; minutes per match: 72.52
- Percentile reference: 8,403 regular midfielder player-seasons, tier 4

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| Non-penalty goals per 90 | 0.55 | 99 | 99 |
| xG per 90 | 0.27 | 93 | 82 |
| xA per 90 | 0.33 | 99 | 98 |
| Key passes per 90 | 1.29 | 99 | 99 |
| Shot assists per 90 | 2.63 | 99 | 98 |
| Passes to penalty area per 90 | 6.35 | 99 | 99 |
| Progressive passes per 90 | 10.38 | 94 | 98 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.55 | 99 | 98 |
| Shots per 90 | 2.93 | 98 | 93 |
| Shots on target, % | 37.29 | 64 | 56 |
| Touches in box per 90 | 3.62 | 96 | 94 |
| Assists per 90 | 0.4 | 99 | 98 |
| Second assists per 90 | 0.35 | 99 | 99 |
| Smart passes per 90 | 3.18 | 99 | 97 |
| Through passes per 90 | 2.98 | 99 | 96 |
| Deep completions per 90 | 3.47 | 99 | 99 |
| Accurate passes to penalty area, % | 67.97 | 98 | 98 |
| Accurate passes, % | 81.15 | 45 | 65 |
| Progressive runs per 90 | 0.99 | 50 | 28 |
| Dribbles per 90 | 3.67 | 78 | 57 |
| Successful dribbles, % | 58.11 | 70 | 80 |
| Fouls suffered per 90 | 0.45 | 5 | 3 |
| Successful attacking actions per 90 | 5.96 | 96 | 94 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Head goals per 90 | 0.05 | 89 | 83 |
| Goal conversion, % | 18.64 | 93 | 93 |
| Third assists per 90 | 0.1 | 94 | 93 |
| Accurate smart passes, % | 51.56 | 79 | 88 |
| Accurate through passes, % | 45 | 94 | 94 |
| Crosses per 90 | 2.58 | 90 | 85 |
| Accurate crosses, % | 42.31 | 86 | 87 |
| Crosses from left flank per 90 | 1.09 | 86 | 78 |
| Accurate crosses from left flank, % | 45.45 | ~92 | ~87 |
| Crosses from right flank per 90 | 1.34 | 88 | 83 |
| Accurate crosses from right flank, % | 33.33 | ~58 | ~52 |
| Crosses to goalie box per 90 | 0.6 | 97 | 96 |
| Deep completed crosses per 90 | 1.09 | 95 | 93 |
| Passes per 90 | 53.46 | 90 | 96 |
| Short / medium passes per 90 | 45.62 | 88 | 95 |
| Accurate short / medium passes, % | 85.75 | 41 | 64 |
| Long passes per 90 | 5.31 | 82 | 92 |
| Accurate long passes, % | 60.75 | 77 | 79 |
| Forward passes per 90 | 19.01 | 94 | 98 |
| Accurate forward passes, % | 72.85 | 63 | 74 |
| Back passes per 90 | 6.75 | 62 | 51 |
| Accurate back passes, % | 95.59 | 74 | 87 |
| Vertical passes per 90 | 17.37 | 77 | 94 |
| Accurate vertical passes, % | 82.86 | 31 | 58 |
| Average pass length, m | 18.84 | 61 | 75 |
| Average long pass length, m | 36.2 | 80 | 86 |
| Received passes per 90 | 45.72 | 97 | 99 |
| Received long passes per 90 | 1.64 | 88 | 80 |
| Accurate progressive passes, % | 86.12 | 93 | 85 |
| Passes to final third per 90 | 9.83 | 90 | 95 |
| Accurate passes to final third, % | 69.19 | 42 | 47 |
| Accelerations per 90 | 0.74 | 72 | 53 |
| PAdj Interceptions | 1.97 | 3 | 11 |
| PAdj Sliding tackles | 0.66 | 55 | 66 |
| Duels per 90 | 11.32 | 3 | 3 |
| Duels won, % | 46.93 | 41 | 82 |
| Defensive duels per 90 | 3.28 | 3 | 9 |
| Defensive duels won, % | 43.94 | 2 | 5 |
| Offensive duels per 90 | 5.31 | 43 | 9 |
| Offensive duels won, % | 54.21 | 93 | 98 |
| Aerial duels per 90 | 0.99 | 6 | 10 |
| Aerial duels won, % | 30 | ~14 | ~38 |
| Fouls per 90 (reversed) | 1.14 | 65 | 54 |
| Interceptions per 90 | 1.49 | 3 | 13 |
| Sliding tackles per 90 | 0.5 | 56 | 68 |
| Shots blocked per 90 | 0 | 6 | 13 |
| Successful defensive actions per 90 | 3.43 | 2 | 7 |
| Yellow cards per 90 (reversed) | 0.3 | 22 | 13 |
````

## Central midfielder and defensive midfielder, tier 5

````text
## Player-season to assess
- Positional group: Midfielder
- Main role: central midfielder; also judge as: defensive midfielder
- Share of appearances by role: central midfielder 47%, defensive midfielder 41%, other positions 12%
- Age: 24
- Competition: Slovenian 1. SNL, season 2020
- Competitive tier: 5 of 8
- Minutes: 2753; matches: 33; minutes per match: 83.42
- Percentile reference: 8,119 regular midfielder player-seasons, tier 5

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| xA per 90 | 0.05 | 38 | 43 |
| Key passes per 90 | 0.17 | 36 | 41 |
| Accurate passes, % | 82.78 | 59 | 52 |
| Progressive passes per 90 | 7.47 | 76 | 74 |
| Passes to final third per 90 | 6.59 | 64 | 56 |
| Progressive runs per 90 | 0.81 | 41 | 47 |
| PAdj Interceptions | 7.19 | 90 | 92 |
| Defensive duels won, % | 68.35 | 97 | 97 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Non-penalty goals per 90 | 0.07 | 49 | 57 |
| xG per 90 | 0.09 | 50 | 62 |
| Touches in box per 90 | 1.01 | 49 | 61 |
| Assists per 90 | 0 | 17 | 19 |
| Shot assists per 90 | 0.54 | 35 | 39 |
| Second assists per 90 | 0 | 23 | 25 |
| Through passes per 90 | 1.39 | 86 | 87 |
| Deep completions per 90 | 0.91 | 68 | 76 |
| Passes to penalty area per 90 | 2.3 | 66 | 76 |
| Accurate long passes, % | 48.25 | 23 | 24 |
| Accurate forward passes, % | 67.7 | 35 | 30 |
| Received passes per 90 | 29.71 | 75 | 71 |
| Accurate progressive passes, % | 73.3 | 35 | 39 |
| Accurate passes to final third, % | 68.72 | 42 | 39 |
| Successful dribbles, % | 60.29 | 79 | 74 |
| PAdj Sliding tackles | 0.78 | 67 | 63 |
| Duels won, % | 51.99 | 74 | 74 |
| Aerial duels won, % | 36.14 | 30 | 22 |
| Fouls per 90 (reversed) | 1.15 | 68 | 72 |
| Shots blocked per 90 | 0.44 | 93 | 93 |
| Successful defensive actions per 90 | 11.66 | 93 | 94 |
| Yellow cards per 90 (reversed) | 0.1 | 79 | 82 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.07 | 46 | 54 |
| Head goals per 90 | 0 | 41 | 42 |
| Shots per 90 | 1.15 | 52 | 62 |
| Shots on target, % | 26.47 | 17 | 23 |
| Goal conversion, % | 5.88 | 26 | 33 |
| Third assists per 90 | 0.03 | 64 | 64 |
| Smart passes per 90 | 0.27 | 34 | 35 |
| Accurate smart passes, % | 25 | few | few |
| Accurate through passes, % | 36.59 | 67 | 70 |
| Accurate passes to penalty area, % | 51.47 | 62 | 62 |
| Crosses per 90 | 1.32 | 65 | 78 |
| Accurate crosses, % | 43.59 | 91 | 85 |
| Crosses from left flank per 90 | 0.17 | 33 | 37 |
| Accurate crosses from left flank, % | 20 | few | few |
| Crosses from right flank per 90 | 1.12 | 84 | 91 |
| Accurate crosses from right flank, % | 48.48 | 96 | 95 |
| Crosses to goalie box per 90 | 0.14 | 60 | 69 |
| Deep completed crosses per 90 | 0.51 | 72 | 83 |
| Passes per 90 | 43.97 | 76 | 73 |
| Short / medium passes per 90 | 37.82 | 74 | 69 |
| Accurate short / medium passes, % | 88.56 | 70 | 65 |
| Long passes per 90 | 4.83 | 78 | 77 |
| Forward passes per 90 | 14.13 | 75 | 72 |
| Back passes per 90 | 5.91 | 48 | 47 |
| Accurate back passes, % | 94.29 | 60 | 52 |
| Vertical passes per 90 | 18.39 | 85 | 85 |
| Accurate vertical passes, % | 91.18 | 77 | 76 |
| Average pass length, m | 18.9 | 59 | 59 |
| Average long pass length, m | 31.96 | 52 | 47 |
| Received long passes per 90 | 0.3 | 24 | 26 |
| Accelerations per 90 | 0.54 | 63 | 71 |
| Dribbles per 90 | 2.3 | 55 | 68 |
| Duels per 90 | 18.66 | 46 | 52 |
| Defensive duels per 90 | 8.01 | 76 | 71 |
| Offensive duels per 90 | 4.43 | 28 | 32 |
| Offensive duels won, % | 45.04 | 61 | 57 |
| Aerial duels per 90 | 2.81 | 62 | 65 |
| Fouls suffered per 90 | 0.84 | 21 | 23 |
| Successful attacking actions per 90 | 2.33 | 54 | 69 |
| Interceptions per 90 | 5.58 | 93 | 94 |
| Sliding tackles per 90 | 0.61 | 69 | 65 |
````

## Winger, tier 8

````text
## Player-season to assess
- Positional group: Forward
- Main role: winger
- Share of appearances by role: winger 88%, other positions 12%
- Age: 23
- Competition: K4 League, season 2024
- Competitive tier: 8 of 8
- Minutes: 599; matches: 10; minutes per match: 59.9
- Percentile reference: 7,412 regular forward player-seasons, tier 8

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| Non-penalty goals per 90 | 0.3 | 68 | 84 |
| xG per 90 | 0.11 | 13 | 27 |
| xA per 90 | 0.08 | 44 | 28 |
| Key passes per 90 | 0.45 | 70 | 58 |
| Shot assists per 90 | 0.9 | 60 | 43 |
| Accurate crosses, % | 38.46 | ~83 | ~81 |
| Progressive runs per 90 | 2.85 | 92 | 84 |
| Dribbles per 90 | 2.4 | 33 | 14 |
| Successful dribbles, % | 50 | ~46 | ~35 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.3 | 62 | 81 |
| Shots per 90 | 1.05 | 9 | 16 |
| Shots on target, % | 28.57 | few | few |
| Goal conversion, % | 28.57 | few | few |
| Touches in box per 90 | 2.4 | 35 | 54 |
| Assists per 90 | 0.15 | 74 | 67 |
| Second assists per 90 | 0 | 25 | 23 |
| Deep completions per 90 | 1.2 | 85 | 80 |
| Passes to penalty area per 90 | 1.65 | 46 | 17 |
| Accurate passes to penalty area, % | 54.55 | ~81 | ~82 |
| Accurate passes, % | 81.73 | 93 | 91 |
| Accelerations per 90 | 0.15 | 20 | 8 |
| Offensive duels won, % | 38.3 | 62 | 36 |
| Fouls suffered per 90 | 1.35 | 47 | 44 |
| Successful attacking actions per 90 | 2.25 | 28 | 11 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Head goals per 90 | 0.15 | 93 | 99 |
| Third assists per 90 | 0 | 34 | 33 |
| Smart passes per 90 | 0 | 5 | 4 |
| Accurate smart passes, % | n/a | n/a | n/a |
| Through passes per 90 | 0 | 3 | 2 |
| Accurate through passes, % | n/a | n/a | n/a |
| Crosses per 90 | 1.95 | 67 | 39 |
| Crosses from left flank per 90 | 1.2 | 82 | 65 |
| Accurate crosses from left flank, % | 62.5 | few | few |
| Crosses from right flank per 90 | 0.75 | 58 | 38 |
| Accurate crosses from right flank, % | 0 | few | few |
| Crosses to goalie box per 90 | 0.3 | 70 | 48 |
| Deep completed crosses per 90 | 0.6 | 68 | 41 |
| Passes per 90 | 29.6 | 84 | 71 |
| Short / medium passes per 90 | 26.89 | 88 | 80 |
| Accurate short / medium passes, % | 86.59 | 93 | 88 |
| Long passes per 90 | 0.9 | 36 | 13 |
| Accurate long passes, % | 16.67 | few | few |
| Forward passes per 90 | 6.61 | 69 | 46 |
| Accurate forward passes, % | 68.18 | 81 | 74 |
| Back passes per 90 | 10.97 | 99 | 98 |
| Accurate back passes, % | 94.52 | 86 | 80 |
| Vertical passes per 90 | 7.51 | 68 | 44 |
| Accurate vertical passes, % | 80 | 82 | 81 |
| Average pass length, m | 17.73 | 65 | 44 |
| Average long pass length, m | 14.16 | 28 | 10 |
| Received passes per 90 | 24.19 | 93 | 87 |
| Received long passes per 90 | 3.76 | 99 | 99 |
| Progressive passes per 90 | 5.71 | 90 | 80 |
| Accurate progressive passes, % | 65.79 | 24 | 20 |
| Passes to final third per 90 | 2.1 | 47 | 27 |
| Accurate passes to final third, % | 78.57 | ~96 | ~95 |
| PAdj Interceptions | 2.5 | 43 | 20 |
| PAdj Sliding tackles | 1.46 | 98 | 98 |
| Duels per 90 | 18.48 | 18 | 24 |
| Duels won, % | 42.28 | 65 | 37 |
| Defensive duels per 90 | 7.21 | 92 | 84 |
| Defensive duels won, % | 52.08 | 31 | 21 |
| Offensive duels per 90 | 7.06 | 18 | 15 |
| Aerial duels per 90 | 1.8 | 15 | 30 |
| Aerial duels won, % | 8.33 | ~1 | ~1 |
| Fouls per 90 (reversed) | 1.65 | 33 | 23 |
| Penalty conversion, % | n/a | n/a | n/a |
| Penalties taken | 0 | 35 | 42 |
````

## Centre-forward, tier 1

This is the forward from the audit who scored 40 and 42 with the current prompt.

````text
## Player-season to assess
- Positional group: Forward
- Main role: centre-forward
- Share of appearances by role: centre-forward 100%
- Age: 31
- Competition: Premier League, season 2022
- Competitive tier: 1 of 8
- Minutes: 2033; matches: 31; minutes per match: 65.58
- Percentile reference: 2,292 regular forward player-seasons, tier 1

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.8 | 98 | 97 |
| Non-penalty goals per 90 | 0.66 | 97 | 95 |
| xG per 90 | 0.8 | 99 | 99 |
| Shots per 90 | 3.01 | 91 | 88 |
| Goal conversion, % | 26.47 | 95 | 92 |
| Touches in box per 90 | 5.05 | 93 | 92 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Head goals per 90 | 0.13 | 90 | 85 |
| Shots on target, % | 52.94 | 91 | 88 |
| xA per 90 | 0.15 | 75 | 85 |
| Assists per 90 | 0.18 | 78 | 83 |
| Key passes per 90 | 0.49 | 66 | 76 |
| Shot assists per 90 | 0.66 | 35 | 48 |
| Deep completions per 90 | 0.8 | 46 | 51 |
| Accurate passes, % | 67.95 | 7 | 8 |
| Received long passes per 90 | 1.55 | 40 | 34 |
| Progressive runs per 90 | 0.8 | 30 | 44 |
| Successful dribbles, % | 38.78 | 8 | 11 |
| Offensive duels won, % | 28.18 | 16 | 25 |
| Aerial duels won, % | 28.41 | 28 | 26 |
| Fouls suffered per 90 | 1.24 | 44 | 45 |
| Successful attacking actions per 90 | 2.57 | 34 | 49 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Second assists per 90 | 0 | 19 | 21 |
| Third assists per 90 | 0 | 29 | 31 |
| Smart passes per 90 | 0.27 | 27 | 32 |
| Accurate smart passes, % | 16.67 | few | few |
| Through passes per 90 | 0.31 | 31 | 40 |
| Accurate through passes, % | 14.29 | few | few |
| Passes to penalty area per 90 | 0.66 | 10 | 15 |
| Accurate passes to penalty area, % | 60 | ~80 | ~74 |
| Crosses per 90 | 0.66 | 24 | 39 |
| Accurate crosses, % | 13.33 | ~1 | ~2 |
| Crosses from left flank per 90 | 0.18 | 20 | 26 |
| Accurate crosses from left flank, % | 0 | few | few |
| Crosses from right flank per 90 | 0.49 | 45 | 60 |
| Accurate crosses from right flank, % | 18.18 | ~6 | ~15 |
| Crosses to goalie box per 90 | 0 | 7 | 11 |
| Deep completed crosses per 90 | 0 | 3 | 5 |
| Passes per 90 | 10.36 | 2 | 3 |
| Short / medium passes per 90 | 9.43 | 1 | 2 |
| Accurate short / medium passes, % | 72.3 | 6 | 9 |
| Long passes per 90 | 0.35 | 11 | 17 |
| Accurate long passes, % | 50 | few | few |
| Forward passes per 90 | 2.21 | 5 | 9 |
| Accurate forward passes, % | 52 | 8 | 12 |
| Back passes per 90 | 2.57 | 2 | 3 |
| Accurate back passes, % | 79.31 | 2 | 3 |
| Vertical passes per 90 | 2.3 | 1 | 1 |
| Accurate vertical passes, % | 76.92 | 58 | 60 |
| Average pass length, m | 14.11 | 15 | 24 |
| Average long pass length, m | 9.17 | 17 | 26 |
| Received passes per 90 | 7.88 | 4 | 6 |
| Progressive passes per 90 | 0.62 | 1 | 1 |
| Accurate progressive passes, % | 71.43 | ~39 | ~46 |
| Passes to final third per 90 | 0.89 | 6 | 9 |
| Accurate passes to final third, % | 55 | ~12 | ~16 |
| Accelerations per 90 | 0.53 | 45 | 62 |
| Dribbles per 90 | 2.17 | 27 | 39 |
| PAdj Interceptions | 1.11 | 3 | 5 |
| PAdj Sliding tackles | 0.07 | 21 | 25 |
| Duels per 90 | 21.29 | 42 | 38 |
| Duels won, % | 29.94 | 5 | 8 |
| Defensive duels per 90 | 2.04 | 8 | 14 |
| Defensive duels won, % | 50 | 27 | 34 |
| Offensive duels per 90 | 9.74 | 49 | 55 |
| Aerial duels per 90 | 3.9 | 56 | 35 |
| Fouls per 90 (reversed) | 0.93 | 69 | 75 |
| Penalty conversion, % | 100 | few | few |
| Penalties taken | 3 | 89 | 86 |
````