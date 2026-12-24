# Step 2.2 — professional ability blocks

Rows: 340,507 (development 254,923, calibration 85,584). All parameters fitted on development rows; reference rows for standardisation and the factor check = development rows with ≥900 minutes.
Decisions applied: D4 (cap), D3 (direction), D6 (GK team outcomes as descriptors), D7 (standardisation), D8 (within-block weights), D9 (factor check).

## 1. Indicators and cap (D4)

| position_group | level_indicators | mean_share_capped | max_share_capped |
|---|---|---|---|
| DEF | 56 | 0.007 | 0.010 |
| FWD | 52 | 0.008 | 0.010 |
| GK | 10 | 0.009 | 0.011 |
| MID | 56 | 0.008 | 0.010 |

## 2. Standardisation pooling (D7), indicator level

| position_group | adjacent_seasons | cell | full_history |
|---|---|---|---|
| DEF | 9 | 1278 | 0 |
| FWD | 157 | 1127 | 3 |
| GK | 1008 | 98 | 181 |
| MID | 43 | 1243 | 1 |

## 3. Block coverage — share of rows with a block score

| position_group | block | coverage | mean_weight |
|---|---|---|---|
| GK | Shot-stopping | 0.998 | 1.794 |
| GK | Command of area | 0.998 | 3.758 |
| GK | Distribution | 0.997 | 3.115 |
| DEF | Finishing | 1.000 | 7.448 |
| DEF | Chance creation | 0.999 | 14.504 |
| DEF | Circulation | 0.999 | 6.970 |
| DEF | Progression | 0.999 | 7.376 |
| DEF | Carrying and 1v1 | 0.999 | 3.463 |
| DEF | Defending | 1.000 | 5.995 |
| DEF | Duelling | 0.998 | 2.415 |
| DEF | Discipline | 1.000 | 1.999 |
| MID | Finishing | 1.000 | 7.522 |
| MID | Chance creation | 0.999 | 15.273 |
| MID | Circulation | 0.999 | 6.949 |
| MID | Progression | 0.999 | 7.353 |
| MID | Carrying and 1v1 | 0.999 | 3.542 |
| MID | Defending | 1.000 | 5.996 |
| MID | Duelling | 0.998 | 2.418 |
| MID | Discipline | 1.000 | 1.999 |
| FWD | Finishing | 1.000 | 7.845 |
| FWD | Chance creation | 0.999 | 15.252 |
| FWD | Circulation | 0.999 | 6.949 |
| FWD | Progression | 0.999 | 7.352 |
| FWD | Carrying and 1v1 | 0.999 | 3.575 |
| FWD | Defending | 1.000 | 2.000 |
| FWD | Duelling | 0.998 | 2.396 |
| FWD | Discipline | 0.999 | 0.999 |

## 4. Confirmatory factor analysis (D9) — a check, not a source

| position_group | model | n_indicators | n_factors | N | converged | CFI | RMSEA | SRMR |
|---|---|---|---|---|---|---|---|---|
| GK | blocks | 10 | 3 | 15378 | True | 0.942 | 0.064 | 0.049 |
| GK | one_factor | 10 | 1 | 15378 | True | 0.410 | 0.197 | 0.154 |
| DEF | blocks | 56 | 8 | 79109 | True | 0.435 | 0.163 | 0.179 |
| DEF | one_factor | 56 | 1 | 79109 | True | 0.259 | 0.185 | 0.148 |
| MID | blocks | 56 | 8 | 59478 | True | 0.497 | 0.155 | 0.153 |
| MID | one_factor | 56 | 1 | 59478 | True | 0.253 | 0.187 | 0.156 |
| FWD | blocks | 52 | 8 | 47426 | True | 0.504 | 0.144 | 0.117 |
| FWD | one_factor | 52 | 1 | 47426 | True | 0.321 | 0.167 | 0.132 |

Conventional guides: CFI ≥ 0.90 (≥ 0.95 good), RMSEA ≤ 0.08 (≤ 0.06 good), SRMR ≤ 0.08. χ² is not interpreted at these sample sizes.

### Indicators with standardised loading < 0.30 on their own block

| position_group | block | metric | loading_blocks |
|---|---|---|---|
| GK | Command of area | Aerial duels won, % | 0.009 |
| GK | Distribution | Accurate vertical passes, % | 0.294 |
| GK | Command of area | Successful defensive actions per 90 | 0.252 |
| DEF | Chance creation | Second assists per 90 | 0.291 |
| DEF | Chance creation | Third assists per 90 | 0.197 |
| DEF | Chance creation | Accurate smart passes, % | 0.028 |
| DEF | Chance creation | Accurate through passes, % | 0.130 |
| DEF | Chance creation | Accurate crosses, % | 0.127 |
| DEF | Chance creation | Accurate crosses from left flank, % | 0.080 |
| DEF | Chance creation | Accurate crosses from right flank, % | 0.117 |
| DEF | Progression | Accurate vertical passes, % | 0.001 |
| DEF | Progression | Accurate passes to final third, % | 0.282 |
| DEF | Progression | Progressive runs per 90 | 0.276 |
| DEF | Progression | Accelerations per 90 | 0.096 |
| DEF | Carrying and 1v1 | Successful dribbles, % | -0.051 |
| DEF | Defending | PAdj Sliding tackles | 0.074 |
| DEF | Carrying and 1v1 | Offensive duels won, % | -0.021 |
| DEF | Defending | Sliding tackles per 90 | 0.103 |
| MID | Chance creation | Third assists per 90 | 0.185 |
| MID | Chance creation | Accurate smart passes, % | 0.091 |
| MID | Chance creation | Accurate through passes, % | 0.207 |
| MID | Chance creation | Accurate crosses, % | 0.142 |
| MID | Chance creation | Accurate crosses from left flank, % | 0.094 |
| MID | Chance creation | Accurate crosses from right flank, % | 0.115 |
| MID | Progression | Progressive runs per 90 | -0.264 |
| MID | Carrying and 1v1 | Successful dribbles, % | 0.035 |
| MID | Carrying and 1v1 | Offensive duels won, % | -0.044 |
| FWD | Chance creation | Second assists per 90 | 0.244 |
| FWD | Chance creation | Third assists per 90 | 0.206 |
| FWD | Chance creation | Accurate smart passes, % | 0.145 |
| FWD | Chance creation | Accurate through passes, % | 0.117 |
| FWD | Chance creation | Accurate passes to penalty area, % | 0.173 |
| FWD | Chance creation | Accurate crosses from left flank, % | 0.241 |
| FWD | Chance creation | Accurate crosses from right flank, % | 0.296 |
| FWD | Circulation | Accurate long passes, % | 0.087 |
| FWD | Progression | Accurate vertical passes, % | 0.250 |
| FWD | Progression | Accurate passes to final third, % | 0.278 |
| FWD | Duelling | Aerial duels won, % | 0.258 |
| FWD | Finishing | Penalty conversion, % | 0.181 |

### Block pairs with factor correlation > 0.90 (blocks may not be distinct)

| position_group | factor_a | factor_b | phi |
|---|---|---|---|
| DEF | Chance creation | Carrying and 1v1 | 0.909 |
| MID | Circulation | Progression | 0.975 |
| FWD | Circulation | Progression | 0.976 |

## 5. Exploratory comparison

| position_group | n_factors | kaiser_factors | parallel_factors | first_eigen_share | ARI_efa_vs_blocks |
|---|---|---|---|---|---|
| GK | 3 | 4.000 | 3.000 | 0.219 | 0.630 |
| DEF | 8 | 13.000 | 11.000 | 0.243 | 0.247 |
| MID | 8 | 11.000 | 10.000 | 0.284 | 0.217 |
| FWD | 8 | 11.000 | 10.000 | 0.265 | 0.230 |

ARI = adjusted Rand index between each indicator's strongest EFA factor and its block (1 = identical grouping, 0 = chance).

## 6. Block score correlations (within-standardised, development reference rows)

**GK**

| block_a | Command of area | Distribution | Shot-stopping |
|---|---|---|---|
| Command of area | 1.000 | -0.160 | 0.040 |
| Distribution | -0.160 | 1.000 | -0.000 |
| Shot-stopping | 0.040 | -0.000 | 1.000 |

**DEF**

| block_a | Carrying and 1v1 | Chance creation | Circulation | Defending | Discipline | Duelling | Finishing | Progression |
|---|---|---|---|---|---|---|---|---|
| Carrying and 1v1 | 1.000 | 0.610 | -0.230 | -0.200 | -0.050 | -0.350 | 0.090 | 0.250 |
| Chance creation | 0.610 | 1.000 | -0.220 | -0.310 | -0.000 | -0.490 | 0.100 | 0.350 |
| Circulation | -0.230 | -0.220 | 1.000 | 0.100 | 0.120 | 0.400 | -0.000 | 0.650 |
| Defending | -0.200 | -0.310 | 0.100 | 1.000 | -0.220 | 0.330 | -0.060 | -0.070 |
| Discipline | -0.050 | -0.000 | 0.120 | -0.220 | 1.000 | 0.140 | -0.030 | 0.060 |
| Duelling | -0.350 | -0.490 | 0.400 | 0.330 | 0.140 | 1.000 | 0.030 | 0.050 |
| Finishing | 0.090 | 0.100 | -0.000 | -0.060 | -0.030 | 0.030 | 1.000 | 0.030 |
| Progression | 0.250 | 0.350 | 0.650 | -0.070 | 0.060 | 0.050 | 0.030 | 1.000 |

**MID**

| block_a | Carrying and 1v1 | Chance creation | Circulation | Defending | Discipline | Duelling | Finishing | Progression |
|---|---|---|---|---|---|---|---|---|
| Carrying and 1v1 | 1.000 | 0.470 | -0.160 | -0.360 | 0.130 | -0.170 | 0.380 | 0.170 |
| Chance creation | 0.470 | 1.000 | -0.000 | -0.460 | 0.270 | -0.340 | 0.470 | 0.330 |
| Circulation | -0.160 | -0.000 | 1.000 | 0.320 | -0.020 | 0.390 | -0.350 | 0.800 |
| Defending | -0.360 | -0.460 | 0.320 | 1.000 | -0.420 | 0.570 | -0.500 | 0.080 |
| Discipline | 0.130 | 0.270 | -0.020 | -0.420 | 1.000 | -0.080 | 0.210 | 0.060 |
| Duelling | -0.170 | -0.340 | 0.390 | 0.570 | -0.080 | 1.000 | -0.410 | 0.220 |
| Finishing | 0.380 | 0.470 | -0.350 | -0.500 | 0.210 | -0.410 | 1.000 | -0.130 |
| Progression | 0.170 | 0.330 | 0.800 | 0.080 | 0.060 | 0.220 | -0.130 | 1.000 |

**FWD**

| block_a | Carrying and 1v1 | Chance creation | Circulation | Defending | Discipline | Duelling | Finishing | Progression |
|---|---|---|---|---|---|---|---|---|
| Carrying and 1v1 | 1.000 | 0.540 | 0.400 | 0.200 | 0.200 | 0.330 | -0.220 | 0.650 |
| Chance creation | 0.540 | 1.000 | 0.550 | 0.170 | 0.270 | 0.230 | -0.110 | 0.700 |
| Circulation | 0.400 | 0.550 | 1.000 | 0.270 | 0.310 | 0.290 | -0.300 | 0.830 |
| Defending | 0.200 | 0.170 | 0.270 | 1.000 | -0.110 | 0.350 | -0.310 | 0.300 |
| Discipline | 0.200 | 0.270 | 0.310 | -0.110 | 1.000 | 0.240 | -0.120 | 0.300 |
| Duelling | 0.330 | 0.230 | 0.290 | 0.350 | 0.240 | 1.000 | -0.220 | 0.330 |
| Finishing | -0.220 | -0.110 | -0.300 | -0.310 | -0.120 | -0.220 | 1.000 | -0.350 |
| Progression | 0.650 | 0.700 | 0.830 | 0.300 | 0.300 | 0.330 | -0.350 | 1.000 |
