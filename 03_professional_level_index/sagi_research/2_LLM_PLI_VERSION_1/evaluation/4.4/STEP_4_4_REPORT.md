# Step 4.4 — professional development over time (§9.5)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

300 trajectories, 1,134 consecutive-season changes (260 with a league change).

## 1. Change distribution

| scope | n | mean_classical | sd_classical | mean_abs_classical | p90_abs_classical | sd_z_classical | mean_llm | sd_llm | mean_abs_llm | p90_abs_llm | sd_z_llm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 1134 | -0.06 | 12.57 | 9.4 | 19.54 | 0.9 | 0.21 | 6.15 | 4.6 | 10 | 1.12 |
| age <=21 | 64 | 2.39 | 13.71 | 10.92 | 20.05 | 1.01 | 1.38 | 4.12 | 3.27 | 7 | 0.77 |
| age 22-25 | 319 | 0.68 | 12.93 | 9.62 | 20.55 | 0.93 | 0.99 | 6.58 | 4.93 | 10.1 | 1.22 |
| age 26-29 | 324 | -0.12 | 12.58 | 9.12 | 19.41 | 0.89 | 0.14 | 5.96 | 4.54 | 10 | 1.1 |
| age 30+ | 427 | -0.93 | 12.08 | 9.23 | 19.23 | 0.86 | -0.49 | 6.14 | 4.59 | 10 | 1.09 |
| band T1-2 | 310 | -0.15 | 12.6 | 9.33 | 18.75 | 0.88 | -0.23 | 7.85 | 6.16 | 12 | 1.42 |
| band T3-4 | 311 | 0.03 | 12.31 | 9.38 | 18.55 | 0.88 | -0.16 | 5.59 | 4.16 | 9.5 | 1.01 |
| band T5-6 | 273 | -0.34 | 11.88 | 8.92 | 19.87 | 0.87 | 0.45 | 5.14 | 3.95 | 9 | 0.94 |
| band T7-8 | 240 | 0.27 | 13.67 | 10.05 | 22.1 | 0.98 | 0.99 | 5.28 | 3.87 | 9.55 | 0.99 |
| pos GK | 274 | 0.96 | 18.24 | 14.05 | 31.91 | 1.18 | 0.73 | 7.49 | 5.89 | 12 | 1.07 |
| pos DEF | 291 | -0.27 | 12.13 | 9.68 | 19.9 | 0.92 | 0.08 | 5.97 | 4.54 | 10 | 1.05 |
| pos MID | 288 | -0.21 | 9.08 | 7.17 | 15.13 | 0.72 | -0.33 | 5.9 | 4.39 | 10 | 1.19 |
| pos FWD | 281 | -0.68 | 8.82 | 6.89 | 14.41 | 0.7 | 0.39 | 5.02 | 3.6 | 8 | 1.16 |

## 2. Decomposition of change (Shapley R² of Δscore on Δraw composite and environment change)

| scope | approach | n | r2_total | raw | environment | residual | corr_d_score_d_raw |
|---|---|---|---|---|---|---|---|
| all | classical | 1133 | 0.271 | 0.265 | 0.007 | 0.729 | 0.509 |
| all | llm | 1133 | 0.092 | 0.065 | 0.028 | 0.908 | 0.239 |
| GK | classical | 273 | 0.168 | 0.164 | 0.004 | 0.832 | 0.408 |
| GK | llm | 273 | 0.188 | 0.131 | 0.057 | 0.812 | 0.357 |
| DEF | classical | 291 | 0.5 | 0.472 | 0.028 | 0.5 | 0.672 |
| DEF | llm | 291 | 0.078 | 0.014 | 0.064 | 0.922 | 0.091 |
| MID | classical | 288 | 0.429 | 0.417 | 0.012 | 0.571 | 0.638 |
| MID | llm | 288 | 0.089 | 0.065 | 0.023 | 0.911 | 0.237 |
| FWD | classical | 281 | 0.329 | 0.319 | 0.01 | 0.671 | 0.559 |
| FWD | llm | 281 | 0.067 | 0.058 | 0.009 | 0.933 | 0.238 |

## 3. Age profile (mean change by age band of the second season)

| age_band | n | d_classical | d_llm | dz_classical | dz_llm | d_raw |
|---|---|---|---|---|---|---|
| <=21 | 64 | 2.39 | 1.38 | 0.17 | 0.25 | 0.09 |
| 22-25 | 319 | 0.68 | 0.99 | 0.05 | 0.18 | -0.03 |
| 26-29 | 324 | -0.12 | 0.14 | -0.01 | 0.02 | -0.02 |
| 30+ | 427 | -0.93 | -0.49 | -0.07 | -0.1 | -0.03 |

## 4. Large changes

> 15 points (or > 1 within-position SD) with |Δ raw composite| < 0.5 and no league change = unexplained.

| approach | share_gt15 | n_gt15 | share_gt15_unexplained | n_gt15_unexplained | share_gt1sd | share_gt1sd_unexplained | n_gt1sd_unexplained |
|---|---|---|---|---|---|---|---|
| classical | 0.207 | 235 | 0.075 | 85 | 0.24 | 0.089 | 101 |
| llm | 0.019 | 22 | 0.005 | 6 | 0.371 | 0.17 | 193 |

## 5. League changes

| approach | n_moves | mean_abs_dz_move | mean_abs_dz_stay | corr_dz_with_d_tier_move | corr_dz_with_d_raw_move | mean_d_up_moves | mean_d_down_moves |
|---|---|---|---|---|---|---|---|
| classical | 260 | 0.781 | 0.661 | -0.029 | 0.53 | 0.43 | 0.977 |
| llm | 260 | 1.007 | 0.79 | -0.235 | 0.169 | 2.226 | -1.207 |

## 6. Agreement on trajectory shape

- pooled Spearman of season-to-season changes: **0.273**
- per-trajectory Spearman (≥ 3 changes, n = 300): median 0.40, IQR -0.40 to 0.80
- sign agreement of changes: 0.55

Figures: `fig_4_4_trajectories.png` (24 cases by strata), `fig_4_4_change_and_age.png`.

**Reading.** Not assumed: stability, age-driven improvement or decline, unchanged scores after a move. No individual trajectory can be shown correct; segments of 4–5 seasons are not career arcs.