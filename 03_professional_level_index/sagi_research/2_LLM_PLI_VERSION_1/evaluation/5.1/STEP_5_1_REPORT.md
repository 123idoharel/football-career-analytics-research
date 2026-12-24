# Step 5.1 — comparing the two approaches (§9.7)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

Shared evaluation observations: 5,633 complete pairs (core 4,499 + trajectory 1,134). Bootstrap 10,000 resamples clustered by player; Holm within families; results exploratory. **Agreement between the approaches is not evidence that either is correct.**

## Agreement

| family | scope | n | spearman | lo | hi | within_tier_pos_spearman | pearson_z |
|---|---|---|---|---|---|---|---|
| all | all | 5633 | 0.473 | 0.45 | 0.496 | 0.485 | 0.584 |
| band | T1-2 | 1426 | 0.388 | 0.34 | 0.433 | 0.543 | 0.505 |
| band | T3-4 | 1432 | 0.374 | 0.325 | 0.421 | 0.51 | 0.494 |
| band | T5-6 | 1405 | 0.387 | 0.337 | 0.435 | 0.498 | 0.478 |
| band | T7-8 | 1370 | 0.319 | 0.267 | 0.369 | 0.385 | 0.392 |
| position | GK | 1173 | 0.496 | 0.446 | 0.541 | 0.418 | 0.47 |
| position | DEF | 1504 | 0.556 | 0.515 | 0.594 | 0.439 | 0.578 |
| position | MID | 1506 | 0.598 | 0.558 | 0.636 | 0.501 | 0.622 |
| position | FWD | 1450 | 0.644 | 0.611 | 0.676 | 0.57 | 0.643 |

## Bland–Altman (raw 0–100, no alignment; and within-position z-scale)

| family | scope | unit | n | mean_diff | mean_diff_lo | mean_diff_hi | loa_lo | loa_hi | prop_bias_slope | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|
| all | all | raw | 5633 | -8.902 | -9.279 | -8.527 | -32.095 | 14.29 | -0.958 | 0 |
| all | all | z | 5633 | -0.012 | -0.04 | 0.014 | -1.819 | 1.794 | 0.004 | 0.366 |
| band | T1-2 | raw | 1426 | -14.077 | -14.823 | -13.309 | -38.498 | 10.344 | -0.809 | 0 |
| band | T1-2 | z | 1426 | -0.039 | -0.1 | 0.022 | -2.134 | 2.057 | 0.254 | 0.213 |
| band | T3-4 | raw | 1432 | -9.352 | -9.987 | -8.694 | -31.049 | 12.344 | -1.032 | 0 |
| band | T3-4 | z | 1432 | 0.09 | 0.043 | 0.138 | -1.592 | 1.771 | -0.111 | 0.001 |
| band | T5-6 | raw | 1405 | -6.637 | -7.283 | -5.974 | -28.04 | 14.766 | -1.213 | 0 |
| band | T5-6 | z | 1405 | 0.072 | 0.025 | 0.121 | -1.531 | 1.675 | -0.312 | 0.008 |
| band | T7-8 | raw | 1370 | -5.368 | -6.035 | -4.71 | -26.675 | 15.939 | -1.178 | 0 |
| band | T7-8 | z | 1370 | -0.178 | -0.234 | -0.124 | -1.936 | 1.579 | -0.205 | 0 |
| position | GK | raw | 1173 | -3.623 | -4.516 | -2.702 | -31.119 | 23.874 | -0.997 | 0 |
| position | GK | z | 1173 | -0.013 | -0.077 | 0.052 | -2.072 | 2.045 | -0.027 | 1 |
| position | DEF | raw | 1504 | -8.427 | -9.094 | -7.763 | -29.889 | 13.035 | -0.961 | 0 |
| position | DEF | z | 1504 | 0.011 | -0.043 | 0.065 | -1.798 | 1.82 | 0.012 | 1 |
| position | MID | raw | 1506 | -9.104 | -9.755 | -8.44 | -29.456 | 11.249 | -1.029 | 0 |
| position | MID | z | 1506 | -0.023 | -0.074 | 0.029 | -1.742 | 1.696 | -0.001 | 1 |
| position | FWD | raw | 1450 | -13.457 | -14.102 | -12.829 | -33.548 | 6.634 | -1.108 | 0 |
| position | FWD | z | 1450 | -0.025 | -0.073 | 0.022 | -1.697 | 1.647 | 0.023 | 1 |

## Equivalence (TOST) on standardised differences, margin ±0.2 SD, by tier band × position

Each approach z-scored within position on the core; mean difference 0 overall by construction, so TOST asks whether the two place each tier band × position at the same relative level.

| band | position | n | mean_diff_z | ci90_lo | ci90_hi | equivalent |
|---|---|---|---|---|---|---|
| T1-2 | DEF | 373 | 0.141 | 0.043 | 0.238 | False |
| T1-2 | FWD | 361 | -0.254 | -0.342 | -0.166 | False |
| T1-2 | GK | 308 | 0.232 | 0.115 | 0.355 | False |
| T1-2 | MID | 384 | -0.229 | -0.322 | -0.135 | False |
| T3-4 | DEF | 385 | 0.148 | 0.073 | 0.221 | False |
| T3-4 | FWD | 379 | 0.064 | -0.006 | 0.134 | True |
| T3-4 | GK | 302 | 0.016 | -0.079 | 0.11 | True |
| T3-4 | MID | 366 | 0.116 | 0.039 | 0.192 | True |
| T5-6 | DEF | 380 | -0.03 | -0.113 | 0.052 | True |
| T5-6 | FWD | 360 | 0.227 | 0.164 | 0.289 | False |
| T5-6 | GK | 280 | -0.035 | -0.142 | 0.073 | True |
| T5-6 | MID | 385 | 0.107 | 0.037 | 0.177 | True |
| T7-8 | DEF | 366 | -0.223 | -0.313 | -0.13 | False |
| T7-8 | FWD | 350 | -0.144 | -0.232 | -0.054 | False |
| T7-8 | GK | 283 | -0.289 | -0.382 | -0.196 | False |
| T7-8 | MID | 371 | -0.082 | -0.175 | 0.008 | True |

Equivalent in 7 of 16 cells.

## Paired between-approach differences from the analyses (95% CI)

| analysis | scope | estimate | lo | hi |
|---|---|---|---|---|
| §9.1b neighbour abs. gap (SD units), LLM − classical | all | 0.079 | 0.066 | 0.092 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | pos GK | 0.069 | 0.041 | 0.098 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | pos DEF | -0.039 | -0.063 | -0.016 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | pos MID | 0.118 | 0.094 | 0.142 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | pos FWD | 0.167 | 0.141 | 0.193 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | band T1-2 | 0.254 | 0.227 | 0.282 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | band T3-4 | 0.061 | 0.037 | 0.085 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | band T5-6 | -0.026 | -0.048 | -0.005 |
| §9.1b neighbour abs. gap (SD units), LLM − classical | band T7-8 | 0.029 | 0.002 | 0.055 |
| §9.4 within-cell Spearman, LLM − classical | all | -0.174 | -0.199 | -0.147 |
| §9.4 within-cell Spearman, LLM − classical | T1-2 | -0.162 | -0.208 | -0.114 |
| §9.4 within-cell Spearman, LLM − classical | T3-4 | -0.17 | -0.221 | -0.117 |
| §9.4 within-cell Spearman, LLM − classical | T5-6 | -0.134 | -0.182 | -0.085 |
| §9.4 within-cell Spearman, LLM − classical | T7-8 | -0.229 | -0.283 | -0.174 |
| §9.4 within-cell Spearman, LLM − classical | GK | 0.067 | 0.004 | 0.128 |
| §9.4 within-cell Spearman, LLM − classical | DEF | -0.438 | -0.489 | -0.383 |
| §9.4 within-cell Spearman, LLM − classical | MID | -0.37 | -0.416 | -0.321 |
| §9.4 within-cell Spearman, LLM − classical | FWD | 0.106 | 0.061 | 0.151 |
| §9.3 Spearman with log mv, LLM − classical | all | -0.145 | -0.178 | -0.114 |
| §9.3 Spearman with log mv, LLM − classical | T1-2 | -0.269 | -0.332 | -0.204 |
| §9.3 Spearman with log mv, LLM − classical | T3-4 | -0.184 | -0.248 | -0.121 |
| §9.3 Spearman with log mv, LLM − classical | T5-6 | -0.067 | -0.137 | 0.003 |
| §9.3 Spearman with log mv, LLM − classical | T7-8 | 0.002 | -0.082 | 0.087 |
| §9.3 Spearman with log mv, LLM − classical | GK | 0.063 | -0.012 | 0.135 |
| §9.3 Spearman with log mv, LLM − classical | DEF | 0 | -0.055 | 0.054 |
| §9.3 Spearman with log mv, LLM − classical | MID | -0.112 | -0.164 | -0.059 |
| §9.3 Spearman with log mv, LLM − classical | FWD | -0.098 | -0.146 | -0.05 |
| §9.3 Spearman with log mv, LLM − classical | <=21 | -0.14 | -0.225 | -0.054 |
| §9.3 Spearman with log mv, LLM − classical | 22-25 | -0.136 | -0.189 | -0.082 |
| §9.3 Spearman with log mv, LLM − classical | 26-29 | -0.196 | -0.256 | -0.137 |
| §9.3 Spearman with log mv, LLM − classical | 30+ | -0.074 | -0.139 | -0.008 |

## Disagreement catalogue

The 50 largest disagreements in each direction on the z-scale, with context, the five core metrics, and the LLM's reasoning and limiting factor: `DISAGREEMENTS.csv`.

By position:

| direction | DEF | FWD | GK | MID |
|---|---|---|---|---|
| LLM higher | 12 | 11 | 19 | 8 |
| classical higher | 12 | 8 | 21 | 9 |

By tier:

| direction | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| LLM higher | 24 | 6 | 6 | 3 | 3 | 4 | 4 | 0 |
| classical higher | 14 | 4 | 7 | 2 | 2 | 3 | 3 | 15 |

Figures: `fig_5_1_bland_altman.png`, `fig_5_1_scatter.png`.