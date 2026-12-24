# Step 4.1 — consistency (§9.1)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

## (a) Repeated LLM assessment (frozen step 3.6, 250 evaluation observations × 5)

| subset | n | icc21 | mad | mean_sd | share_span_gt10 | mean_pairwise_spearman |
|---|---|---|---|---|---|---|
| all | 250 | 0.871 | 1.431 | 1.869 | 0.052 | 0.856 |
| pos DEF | 64 | 0.847 | 1.444 | 1.882 | 0.047 | 0.773 |
| pos FWD | 64 | 0.827 | 1.325 | 1.728 | 0 | 0.77 |
| pos GK | 62 | 0.829 | 1.938 | 2.525 | 0.161 | 0.83 |
| pos MID | 60 | 0.884 | 1.008 | 1.329 | 0 | 0.849 |
| tier 1-2 | 63 | 0.902 | 1.441 | 1.881 | 0.063 | 0.908 |
| tier 3-4 | 63 | 0.856 | 1.488 | 1.944 | 0.063 | 0.841 |
| tier 5-6 | 62 | 0.694 | 1.341 | 1.762 | 0.032 | 0.679 |
| tier 7-8 | 62 | 0.791 | 1.454 | 1.89 | 0.048 | 0.822 |

- Two-pass agreement on the full evaluation sample: ICC(2,1) = 0.851; reliability of the two-pass mean (Spearman–Brown) = **0.920** → correlation ceiling √ = 0.959 (used for attenuation correction in 4.5 / 5.1).
- Classical analogue — width of the 90% score interval (core sample), by tier band:

| band | mean | 25% | 50% | 75% |
|---|---|---|---|---|
| T1-2 | 23.5 | 14.5 | 18.4 | 28.5 |
| T3-4 | 23.6 | 14.6 | 18.4 | 28.4 |
| T5-6 | 23 | 14.4 | 18.4 | 27.3 |
| T7-8 | 22.4 | 14.6 | 18.2 | 26.4 |

## (b) Consistency between similar profiles (core sample, same neighbour pairs for both)

Neighbours: k = 10 in the approved metric set of the position (z-standardised), same position and tier band, exposure and age band equal or adjacent (E4). 45,000 pairs from 4,500 observations (mean 10.0 neighbours).

| scope | n_obs | n_pairs | mean_abs_classical | mean_abs_llm | gt10_classical | gt10_llm | gt20_classical | gt20_llm |
|---|---|---|---|---|---|---|---|---|
| all | 4500 | 45000 | 8.652 | 3.915 | 0.34 | 0.059 | 0.077 | 0.002 |
| pos GK | 900 | 9000 | 10.169 | 5.078 | 0.384 | 0.125 | 0.147 | 0.007 |
| pos DEF | 1200 | 12000 | 9.792 | 3.987 | 0.408 | 0.056 | 0.107 | 0.001 |
| pos MID | 1200 | 12000 | 7.854 | 3.674 | 0.309 | 0.042 | 0.044 | 0 |
| pos FWD | 1200 | 12000 | 7.171 | 3.212 | 0.268 | 0.029 | 0.028 | 0.001 |
| band T1-2 | 1126 | 11260 | 8.957 | 4.985 | 0.359 | 0.12 | 0.079 | 0.006 |
| band T3-4 | 1125 | 11250 | 8.617 | 3.791 | 0.33 | 0.044 | 0.077 | 0 |
| band T5-6 | 1124 | 11240 | 8.541 | 3.315 | 0.335 | 0.024 | 0.077 | 0 |
| band T7-8 | 1125 | 11250 | 8.492 | 3.566 | 0.334 | 0.047 | 0.074 | 0.001 |

Paired difference LLM − classical in per-observation mean |Δ| (bootstrap 10,000, clustered by player):

| scope | diff_raw_llm_minus_cl | diff_raw_lo | diff_raw_hi | mean_absz_classical | mean_absz_llm | diff_z_llm_minus_cl | diff_z_lo | diff_z_hi | p_boot_z |
|---|---|---|---|---|---|---|---|---|---|
| all | -4.737 | -4.857 | -4.618 | 0.648 | 0.728 | 0.079 | 0.066 | 0.092 | 0 |
| pos GK | -5.091 | -5.434 | -4.754 | 0.659 | 0.729 | 0.069 | 0.041 | 0.098 | 0 |
| pos DEF | -5.805 | -6.037 | -5.579 | 0.741 | 0.702 | -0.039 | -0.063 | -0.016 | 0.002 |
| pos MID | -4.18 | -4.376 | -3.99 | 0.623 | 0.741 | 0.118 | 0.094 | 0.142 | 0 |
| pos FWD | -3.96 | -4.131 | -3.784 | 0.573 | 0.739 | 0.167 | 0.141 | 0.193 | 0 |
| band T1-2 | -3.971 | -4.206 | -3.733 | 0.669 | 0.923 | 0.254 | 0.227 | 0.282 | 0 |
| band T3-4 | -4.826 | -5.064 | -4.589 | 0.643 | 0.704 | 0.061 | 0.037 | 0.085 | 0 |
| band T5-6 | -5.226 | -5.451 | -5.008 | 0.639 | 0.613 | -0.026 | -0.048 | -0.005 | 0.015 |
| band T7-8 | -4.925 | -5.164 | -4.686 | 0.641 | 0.67 | 0.029 | 0.002 | 0.055 | 0.034 |

**Reading.** On the raw 0–100 scale the LLM's neighbour gaps are smaller (3.91 vs 8.65 points) — partly because its scores span a narrower range. In within-position SD units the gaps are 0.728 (LLM) vs 0.648 (classical), difference +0.079 [+0.066, +0.092]. A consistency assessment, not a correctness claim: similar raw profiles can differ in ways the metric distance does not capture.

The 25 largest gaps per approach are in `LARGEST_GAPS.csv` (with the other approach's gap for the same pair and the §9.4 raw composite of each side).

Figures: `fig_4_1_neighbour_differences.png`, `fig_4_1_llm_repeat_spread.png`.