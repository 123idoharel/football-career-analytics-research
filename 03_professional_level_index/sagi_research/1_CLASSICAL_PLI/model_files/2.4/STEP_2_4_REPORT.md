# Step 2.4 — competitive-context adjustment (D13)

Units: within-league standard deviations of each block. δ > 0 = a stronger environment (a player's within-league score falls when he moves into it). Estimated on dev-fit adjacent-season pairs; player ability cancels in the first difference.

## Size of the environment effect: tier 1 minus tier 8

| position_group | block | n_movers | T1_minus_T8_C1 | T1_minus_T8_C3 | corr_C3_C1 | corr_C3_C2 |
|---|---|---|---|---|---|---|
| GK | Shot-stopping | 2008 | 0.216 | 0.068 | 0.051 | 0.381 |
| GK | Command of area | 2008 | -0.844 | -0.989 | 0.497 | 0.502 |
| GK | Distribution | 2007 | 0.759 | 1.028 | 0.578 | 0.430 |
| DEF | Finishing | 11771 | 0.490 | 0.524 | 0.616 | 0.576 |
| DEF | Chance creation | 11750 | 0.739 | 0.743 | 0.730 | 0.681 |
| DEF | Circulation | 11750 | 1.591 | 1.612 | 0.815 | 0.768 |
| DEF | Progression | 11750 | 1.783 | 1.905 | 0.845 | 0.728 |
| DEF | Carrying and 1v1 | 11750 | 0.378 | 0.472 | 0.594 | 0.537 |
| DEF | Defending | 11771 | -0.551 | -0.613 | 0.471 | 0.691 |
| DEF | Duelling | 11744 | 0.482 | 0.480 | 0.559 | 0.562 |
| DEF | Discipline | 11771 | 0.089 | 0.132 | 0.184 | 0.680 |
| MID | Finishing | 8047 | 0.733 | 0.877 | 0.722 | 0.554 |
| MID | Chance creation | 8041 | 1.211 | 1.261 | 0.802 | 0.741 |
| MID | Circulation | 8041 | 1.456 | 1.400 | 0.706 | 0.796 |
| MID | Progression | 8041 | 1.815 | 1.843 | 0.801 | 0.764 |
| MID | Carrying and 1v1 | 8041 | 0.651 | 0.875 | 0.703 | 0.486 |
| MID | Defending | 8047 | -0.228 | -0.363 | 0.483 | 0.420 |
| MID | Duelling | 8030 | 0.267 | 0.308 | 0.428 | 0.454 |
| MID | Discipline | 8047 | 0.125 | 0.114 | 0.248 | 0.600 |
| FWD | Finishing | 7878 | 1.004 | 1.178 | 0.791 | 0.735 |
| FWD | Chance creation | 7872 | 1.018 | 1.110 | 0.768 | 0.729 |
| FWD | Circulation | 7872 | 0.905 | 0.804 | 0.553 | 0.807 |
| FWD | Progression | 7872 | 0.843 | 0.846 | 0.636 | 0.722 |
| FWD | Carrying and 1v1 | 7872 | 0.642 | 0.785 | 0.667 | 0.606 |
| FWD | Defending | 7878 | -0.089 | -0.148 | 0.234 | 0.380 |
| FWD | Duelling | 7869 | 0.232 | 0.323 | 0.332 | 0.596 |
| FWD | Discipline | 7872 | 0.321 | 0.320 | 0.364 | 0.544 |

## §4.4.1 — how much survives conditioning, and up- vs down-moves

Tier slope = change in δ per tier step (negative = lower tiers weaker). 'Surviving' = conditioned slope / raw slope. Up and down slopes come from separate fits using only upward or only downward movers (plus stayers); their divergence measures residual selection.

| position_group | block | tier_slope_raw | tier_slope_conditioned | share_surviving_conditioning | tier_slope_up | tier_slope_down | corr_up_down | coef_z_A |
|---|---|---|---|---|---|---|---|---|
| GK | Shot-stopping | -0.211 | -0.010 | 0.046 | -0.035 | -0.002 | -0.195 | -0.925 |
| GK | Command of area | 0.152 | 0.125 | 0.820 | 0.132 | 0.104 | 0.104 | -0.695 |
| GK | Distribution | -0.169 | -0.126 | 0.743 | -0.135 | -0.046 | -0.142 | -0.718 |
| DEF | Finishing | -0.156 | -0.071 | 0.455 | -0.079 | -0.063 | 0.374 | -0.644 |
| DEF | Chance creation | -0.121 | -0.094 | 0.776 | -0.115 | -0.070 | 0.513 | -0.264 |
| DEF | Circulation | -0.247 | -0.204 | 0.825 | -0.198 | -0.221 | 0.862 | -0.360 |
| DEF | Progression | -0.306 | -0.238 | 0.777 | -0.257 | -0.232 | 0.907 | -0.414 |
| DEF | Carrying and 1v1 | -0.093 | -0.061 | 0.653 | -0.090 | -0.038 | 0.282 | -0.370 |
| DEF | Defending | 0.080 | 0.072 | 0.901 | 0.085 | 0.063 | 0.702 | -0.418 |
| DEF | Duelling | -0.104 | -0.071 | 0.680 | -0.056 | -0.099 | 0.624 | -0.376 |
| DEF | Discipline | -0.045 | -0.018 | 0.400 | -0.025 | -0.017 | 0.558 | -0.519 |
| MID | Finishing | -0.160 | -0.113 | 0.704 | -0.087 | -0.130 | 0.387 | -0.390 |
| MID | Chance creation | -0.220 | -0.169 | 0.768 | -0.190 | -0.158 | 0.608 | -0.325 |
| MID | Circulation | -0.196 | -0.168 | 0.856 | -0.182 | -0.165 | 0.713 | -0.289 |
| MID | Progression | -0.272 | -0.223 | 0.822 | -0.250 | -0.209 | 0.750 | -0.309 |
| MID | Carrying and 1v1 | -0.165 | -0.115 | 0.695 | -0.115 | -0.106 | 0.696 | -0.419 |
| MID | Defending | 0.052 | 0.051 | 0.982 | 0.040 | 0.053 | 0.451 | -0.237 |
| MID | Duelling | -0.074 | -0.042 | 0.569 | -0.068 | -0.041 | 0.263 | -0.454 |
| MID | Discipline | -0.044 | -0.023 | 0.520 | -0.026 | -0.021 | 0.388 | -0.405 |
| FWD | Finishing | -0.274 | -0.150 | 0.549 | -0.122 | -0.182 | 0.699 | -0.467 |
| FWD | Chance creation | -0.213 | -0.140 | 0.660 | -0.166 | -0.118 | 0.649 | -0.400 |
| FWD | Circulation | -0.111 | -0.097 | 0.875 | -0.110 | -0.088 | 0.758 | -0.261 |
| FWD | Progression | -0.121 | -0.102 | 0.842 | -0.117 | -0.087 | 0.700 | -0.206 |
| FWD | Carrying and 1v1 | -0.127 | -0.094 | 0.738 | -0.098 | -0.097 | 0.615 | -0.277 |
| FWD | Defending | 0.042 | 0.026 | 0.609 | 0.007 | 0.049 | 0.471 | -0.388 |
| FWD | Duelling | -0.062 | -0.043 | 0.696 | -0.056 | -0.030 | 0.400 | -0.541 |
| FWD | Discipline | -0.061 | -0.039 | 0.638 | -0.059 | -0.010 | 0.310 | -0.329 |

## §4.4.2 — composition

R² of league-period offsets (C3) on league-period composition (mean age, mean minutes, share ≤21):

| position_group | block | composition_R2 |
|---|---|---|
| GK | Shot-stopping | 0.053 |
| GK | Command of area | 0.061 |
| GK | Distribution | 0.190 |
| DEF | Finishing | 0.254 |
| DEF | Chance creation | 0.313 |
| DEF | Circulation | 0.215 |
| DEF | Progression | 0.274 |
| DEF | Carrying and 1v1 | 0.236 |
| DEF | Defending | 0.132 |
| DEF | Duelling | 0.214 |
| DEF | Discipline | 0.151 |
| MID | Finishing | 0.150 |
| MID | Chance creation | 0.343 |
| MID | Circulation | 0.370 |
| MID | Progression | 0.388 |
| MID | Carrying and 1v1 | 0.149 |
| MID | Defending | 0.044 |
| MID | Duelling | 0.163 |
| MID | Discipline | 0.200 |
| FWD | Finishing | 0.369 |
| FWD | Chance creation | 0.298 |
| FWD | Circulation | 0.298 |
| FWD | Progression | 0.296 |
| FWD | Carrying and 1v1 | 0.248 |
| FWD | Defending | 0.102 |
| FWD | Duelling | 0.265 |
| FWD | Discipline | 0.206 |
