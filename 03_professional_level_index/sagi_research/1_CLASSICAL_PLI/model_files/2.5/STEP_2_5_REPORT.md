# Step 2.5 — aggregation, weighting and configuration selection (D14, D15)

All metrics on dev-holdout players (never evaluation, never market value).

- **mover_mse**: mean squared change of the composite for players who change league, after removing the dev-fit stayers' expected change for their age band — lower = scores more consistent across environments.
- **stayer_persistence**: Spearman of the composite between adjacent seasons in the same league.
- **within_cell_sd**: median SD of the composite within (league, season, position) — §9.4 floor 0.25.
- **spearman_core_9_4**, **neighbour_gap_9_1b**: reported, not maximised.

## Weights

| position_group | block | W1_equal | W2_prior | W3_prior_corr_adj | W4_reliability | W5_one_factor |
|---|---|---|---|---|---|---|
| DEF | Carrying and 1v1 | 0.125 | 0.060 | 0.054 | 0.168 | 0.207 |
| DEF | Chance creation | 0.125 | 0.080 | 0.068 | 0.150 | 0.230 |
| DEF | Circulation | 0.125 | 0.120 | 0.093 | 0.134 | 0.126 |
| DEF | Defending | 0.125 | 0.220 | 0.268 | 0.122 | 0.144 |
| DEF | Discipline | 0.125 | 0.100 | 0.133 | 0.098 | 0.015 |
| DEF | Duelling | 0.125 | 0.220 | 0.198 | 0.112 | 0.206 |
| DEF | Finishing | 0.125 | 0.060 | 0.084 | 0.097 | 0.033 |
| DEF | Progression | 0.125 | 0.140 | 0.102 | 0.119 | 0.039 |
| FWD | Carrying and 1v1 | 0.125 | 0.140 | 0.079 | 0.146 | 0.143 |
| FWD | Chance creation | 0.125 | 0.180 | 0.098 | 0.118 | 0.149 |
| FWD | Circulation | 0.125 | 0.080 | 0.041 | 0.147 | 0.162 |
| FWD | Defending | 0.125 | 0.050 | 0.041 | 0.120 | 0.085 |
| FWD | Discipline | 0.125 | 0.050 | 0.041 | 0.130 | 0.082 |
| FWD | Duelling | 0.125 | 0.080 | 0.054 | 0.107 | 0.106 |
| FWD | Finishing | 0.125 | 0.320 | 0.600 | 0.083 | 0.090 |
| FWD | Progression | 0.125 | 0.100 | 0.046 | 0.148 | 0.183 |
| GK | Command of area | 0.333 | 0.200 | 0.198 | 0.628 | 0.443 |
| GK | Distribution | 0.333 | 0.250 | 0.259 | 0.328 | 0.424 |
| GK | Shot-stopping | 0.333 | 0.550 | 0.543 | 0.044 | 0.134 |
| MID | Carrying and 1v1 | 0.125 | 0.100 | 0.104 | 0.145 | 0.121 |
| MID | Chance creation | 0.125 | 0.160 | 0.142 | 0.134 | 0.139 |
| MID | Circulation | 0.125 | 0.160 | 0.144 | 0.137 | 0.116 |
| MID | Defending | 0.125 | 0.120 | 0.138 | 0.132 | 0.177 |
| MID | Discipline | 0.125 | 0.080 | 0.107 | 0.113 | 0.089 |
| MID | Duelling | 0.125 | 0.100 | 0.104 | 0.092 | 0.150 |
| MID | Finishing | 0.125 | 0.100 | 0.109 | 0.122 | 0.164 |
| MID | Progression | 0.125 | 0.180 | 0.152 | 0.125 | 0.045 |

## All configurations

| context | scheme | mover_mse | mover_bias_up | mover_bias_down | n_movers | stayer_persistence | within_cell_sd | spearman_core_9_4 | neighbour_gap_9_1b |
|---|---|---|---|---|---|---|---|---|---|
| C0 | W1_equal | 0.140 | -0.185 | 0.175 | 7801 | 0.575 | 0.331 | 0.482 | 0.611 |
| C0 | W2_prior | 0.157 | -0.201 | 0.195 | 7801 | 0.580 | 0.341 | 0.701 | 0.601 |
| C0 | W3_prior_corr_adj | 0.156 | -0.189 | 0.186 | 7801 | 0.528 | 0.318 | 0.747 | 0.622 |
| C0 | W4_reliability | 0.157 | -0.184 | 0.173 | 7801 | 0.589 | 0.355 | 0.398 | 0.616 |
| C0 | W5_one_factor | 0.150 | -0.174 | 0.164 | 7801 | 0.565 | 0.347 | 0.364 | 0.617 |
| C1 | W1_equal | 0.105 | -0.027 | 0.017 | 7801 | 0.649 | 0.331 | 0.482 | 0.569 |
| C1 | W2_prior | 0.115 | -0.026 | 0.020 | 7801 | 0.658 | 0.341 | 0.701 | 0.552 |
| C1 | W3_prior_corr_adj | 0.117 | -0.027 | 0.026 | 7801 | 0.613 | 0.318 | 0.747 | 0.570 |
| C1 | W4_reliability | 0.120 | -0.030 | 0.018 | 7801 | 0.655 | 0.355 | 0.397 | 0.578 |
| C1 | W5_one_factor | 0.119 | -0.029 | 0.018 | 7801 | 0.623 | 0.347 | 0.364 | 0.584 |
| C2 | W1_equal | 0.116 | -0.070 | 0.071 | 7801 | 0.651 | 0.331 | 0.482 | 0.611 |
| C2 | W2_prior | 0.128 | -0.078 | 0.084 | 7801 | 0.656 | 0.341 | 0.701 | 0.603 |
| C2 | W3_prior_corr_adj | 0.130 | -0.076 | 0.086 | 7801 | 0.616 | 0.318 | 0.747 | 0.622 |
| C2 | W4_reliability | 0.132 | -0.073 | 0.072 | 7801 | 0.661 | 0.355 | 0.398 | 0.619 |
| C2 | W5_one_factor | 0.129 | -0.071 | 0.072 | 7801 | 0.627 | 0.347 | 0.363 | 0.622 |
| C3 | W1_equal | 0.100 | -0.016 | 0.009 | 7801 | 0.707 | 0.331 | 0.482 | 0.605 |
| C3 | W2_prior | 0.110 | -0.015 | 0.012 | 7801 | 0.709 | 0.341 | 0.701 | 0.602 |
| C3 | W3_prior_corr_adj | 0.114 | -0.017 | 0.018 | 7801 | 0.671 | 0.318 | 0.747 | 0.620 |
| C3 | W4_reliability | 0.115 | -0.019 | 0.010 | 7801 | 0.709 | 0.355 | 0.397 | 0.612 |
| C3 | W5_one_factor | 0.115 | -0.018 | 0.012 | 7801 | 0.676 | 0.347 | 0.363 | 0.619 |
| C4 | W1_equal | 0.099 | -0.025 | 0.022 | 7801 | 0.677 | 0.331 | 0.482 | 0.588 |
| C4 | W2_prior | 0.108 | -0.025 | 0.026 | 7801 | 0.682 | 0.341 | 0.701 | 0.578 |
| C4 | W3_prior_corr_adj | 0.112 | -0.028 | 0.032 | 7801 | 0.641 | 0.318 | 0.747 | 0.596 |
| C4 | W4_reliability | 0.114 | -0.027 | 0.022 | 7801 | 0.684 | 0.355 | 0.397 | 0.598 |
| C4 | W5_one_factor | 0.113 | -0.029 | 0.026 | 7801 | 0.648 | 0.347 | 0.363 | 0.604 |

## Selection

- Context: **C3** — lowest W3 mover MSE (ties within 2% -> simpler); best 0.1120; tied set ['C3', 'C4']
- Scheme: **W2_prior** — highest holdout stayer persistence among schemes passing the §9.4 floor

## Perturbation (selected context; 500 Dirichlet draws, concentration 50·w)

| context | position_group | scheme | median_spearman | p05_spearman | median_max_tier_shift_sd | p95_max_tier_shift_sd |
|---|---|---|---|---|---|---|
| C3 | GK | W1_equal | 0.976 | 0.908 | 0.171 | 0.453 |
| C3 | GK | W2_prior | 0.981 | 0.927 | 0.142 | 0.376 |
| C3 | GK | W3_prior_corr_adj | 0.983 | 0.924 | 0.141 | 0.375 |
| C3 | GK | W4_reliability | 0.996 | 0.967 | 0.135 | 0.368 |
| C3 | GK | W5_one_factor | 0.986 | 0.915 | 0.181 | 0.541 |
| C3 | DEF | W1_equal | 0.972 | 0.918 | 0.127 | 0.390 |
| C3 | DEF | W2_prior | 0.974 | 0.913 | 0.155 | 0.449 |
| C3 | DEF | W3_prior_corr_adj | 0.969 | 0.897 | 0.170 | 0.482 |
| C3 | DEF | W4_reliability | 0.974 | 0.924 | 0.126 | 0.351 |
| C3 | DEF | W5_one_factor | 0.976 | 0.917 | 0.104 | 0.327 |
| C3 | MID | W1_equal | 0.976 | 0.928 | 0.107 | 0.324 |
| C3 | MID | W2_prior | 0.983 | 0.936 | 0.093 | 0.273 |
| C3 | MID | W3_prior_corr_adj | 0.979 | 0.936 | 0.100 | 0.295 |
| C3 | MID | W4_reliability | 0.977 | 0.932 | 0.107 | 0.293 |
| C3 | MID | W5_one_factor | 0.967 | 0.904 | 0.117 | 0.345 |
| C3 | FWD | W1_equal | 0.987 | 0.967 | 0.053 | 0.138 |
| C3 | FWD | W2_prior | 0.988 | 0.963 | 0.046 | 0.111 |
| C3 | FWD | W3_prior_corr_adj | 0.991 | 0.963 | 0.043 | 0.112 |
| C3 | FWD | W4_reliability | 0.990 | 0.975 | 0.051 | 0.132 |
| C3 | FWD | W5_one_factor | 0.992 | 0.979 | 0.044 | 0.105 |