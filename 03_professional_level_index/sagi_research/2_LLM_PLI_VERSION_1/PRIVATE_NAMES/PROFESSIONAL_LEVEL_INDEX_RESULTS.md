# Professional Level Index — results

Classical index (frozen 2026-12-23, `classical_sha256 68bd05f42e02ee12ccb562137fbb11ce5294191e27f7e5f51f420b3c9705525d`, output `bf2f1363922bb34b85fb1d332c3874f3fe257f4a2a9e3012a42fb83aaecd9123`) and LLM index (frozen 2026-12-23, `llm_sha256 24985fd1c654e52d8cf420bea25847ddb76e6c6e6deb1a22ef812ec8f6bdc0ee`, output `ea3867d98d3d22fe5c2a2d81faa42f87647da7f6477f7932eb7e43e4c250c4f7`; configuration baseline, model `claude-haiku-5-5`). Hashes re-verified when this file was built; both indices were refrozen on 2026-12-23 after a first evaluation, including market value and awards, had been seen (E17), so this is not a blind test. Superseded results: `_v1_archive_before_refreeze/`.

Paths are relative to `PL_EVALUATION_STEP/`. Decisions: `EVAL_DECISIONS.md` (E1–E12 pre-specified before any §9 statistic; later entries post-hoc). There is no ground-truth label: no analysis below establishes that either index is correct.

## Key findings

Rewritten 2026-12-23 after both indices were refrozen (E17). The first evaluation, including market value and awards, had
been seen before the refreezes, so nothing here is a blind test. Findings are descriptive and exploratory.

1. **Consistency.** LLM: ICC(2,1) 0.871 over five repeats, 5.2% of observations span more than 10 points, two-pass reliability
   0.920. Neighbour gaps in within-position SD units favour the classical index (0.648 vs 0.728, +0.079 [0.066, 0.092]).
2. **Scale.** Weighted core: classical mean 47.6, SD 12.4; LLM 40.1, SD 5.3. LLM scores cluster near 39, with second peaks near
   50 (tiers 1–4) and 33 (tiers 7–8).
3. **Tier.** η² on the same weighted core: classical 0.18, LLM 0.23. For the LLM it depends on the configuration (development
   rows: baseline 0.28, E1 0.34, E2 0.15; classical 0.24).
4. **Within environments** the classical index follows the raw composite more closely (0.60 vs 0.42), strongly for DEF and MID;
   the LLM does for GK and FWD. The composite shares its indicators with the LLM selection rule.
5. **Change over time.** Raw change explains 26% of classical and 6.5% of LLM score change (goalkeepers 16% and 13%).
6. **Market value.** Pooled: classical 0.56, LLM 0.41 (−0.15 [−0.18, −0.11]). Within positions the averages are 0.57 and 0.52: the
   pooled LLM value is lowered by different score levels between positions.
7. **Awards.** Top 10% of position: 23 of 24 rows (classical) and 22 of 24 (LLM), covering 14 players.
8. **Agreement.** Spearman 0.47 [0.45, 0.50]; 0.53 without goalkeepers; 0.50 (GK) to 0.64 (FWD) within positions.
9. **Goalkeepers.** Tier offsets removed the extreme league means (Uzbek Super League 99.2 → 39.6), but the median 90%
   interval is still 46 points; report them separately. 40 of the 100 largest disagreements are goalkeepers.
10. **Recognition.** The model believed it recognised 2.7% of players (17% in tier 1) and was right for 0.37%. Scores were 2.4
    points above the position-and-tier mean when it believed so and 5.1 when it was right.

---

## §9.1 Consistency  (step 4.1)

### (a) Repeated LLM assessment (frozen step 3.6, 250 evaluation observations × 5)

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

### (b) Consistency between similar profiles (core sample, same neighbour pairs for both)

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

Figures: `4.1/fig_4_1_neighbour_differences.png`, `4.1/fig_4_1_llm_repeat_spread.png`.

---

## §9.2 Professional level score distributions  (step 4.2)

Population-level rows for the evaluation core use the §8.6 weights. Differences between the two approaches are reported **without alignment** — the two scales are separately calibrated.

### Overall

| source | group | n | mean | sd | p5 | p25 | median | p75 | p95 | iqr |
|---|---|---|---|---|---|---|---|---|---|---|
| classical — population | all | 427506 | 48.2 | 12.6 | 30.1 | 39 | 47 | 56 | 71.1 | 17 |
| classical — eval core (weighted) | all | 4500 | 47.6 | 12.4 | 29.7 | 38.7 | 46.3 | 55.2 | 70 | 16.5 |
| LLM — eval core (weighted) | all | 4500 | 40.1 | 5.3 | 33 | 38 | 39 | 42 | 50 | 4 |

### By position

| source | group | n | mean | sd | p5 | p25 | median | p75 | p95 | iqr |
|---|---|---|---|---|---|---|---|---|---|---|
| LLM — eval core (weighted) | DEF | 1200 | 41.8 | 5 | 35 | 39 | 40 | 45 | 50 | 6 |
| classical — eval core (weighted) | DEF | 1200 | 48.8 | 12.6 | 30.6 | 39.6 | 47.3 | 57.5 | 71.1 | 17.9 |
| classical — population | DEF | 160806 | 49.3 | 13.4 | 30.1 | 39.4 | 47.8 | 58.2 | 73.2 | 18.8 |
| LLM — eval core (weighted) | FWD | 1200 | 36.1 | 4 | 30 | 33 | 36.5 | 39 | 42 | 6 |
| classical — eval core (weighted) | FWD | 1200 | 46.9 | 11.6 | 29.3 | 38.5 | 45.8 | 54 | 68.1 | 15.5 |
| classical — population | FWD | 107232 | 47.3 | 11.4 | 30.3 | 39.3 | 46.5 | 54.4 | 67.5 | 15.1 |
| LLM — eval core (weighted) | GK | 900 | 42.2 | 6.2 | 33 | 38 | 40.3 | 47 | 52.5 | 9 |
| classical — eval core (weighted) | GK | 900 | 44.4 | 14.8 | 29.6 | 32.8 | 40.2 | 52.1 | 75.5 | 19.3 |
| classical — population | GK | 33730 | 45.4 | 15 | 30 | 33.2 | 41.1 | 53 | 75.9 | 19.8 |
| LLM — eval core (weighted) | MID | 1200 | 40.6 | 4.4 | 34 | 38 | 40 | 42 | 50 | 4 |
| classical — eval core (weighted) | MID | 1200 | 47.5 | 11.9 | 29.1 | 39.4 | 46.8 | 55.2 | 68.1 | 15.8 |
| classical — population | MID | 125738 | 48.3 | 11.7 | 30.2 | 40.2 | 47.7 | 55.8 | 68.7 | 15.6 |

### By tier

| source | group | n | mean | sd | p5 | p25 | median | p75 | p95 | iqr |
|---|---|---|---|---|---|---|---|---|---|---|
| LLM — eval core (weighted) | 1 | 563 | 45.1 | 7.6 | 34.5 | 39 | 43 | 51 | 58 | 12 |
| classical — eval core (weighted) | 1 | 563 | 62.5 | 12.1 | 42 | 53.5 | 63.5 | 70.7 | 82 | 17.2 |
| classical — population | 1 | 20462 | 63.3 | 12.1 | 43 | 54.6 | 63.7 | 71.8 | 82.9 | 17.2 |
| LLM — eval core (weighted) | 2 | 563 | 44.1 | 6 | 35.5 | 39 | 42.5 | 50 | 53.5 | 11 |
| classical — eval core (weighted) | 2 | 563 | 56.3 | 11.7 | 37.7 | 48.1 | 55.7 | 65.1 | 75.8 | 17.1 |
| classical — population | 2 | 25650 | 56.7 | 11.7 | 38.2 | 48.2 | 55.9 | 65.2 | 76.6 | 17 |
| LLM — eval core (weighted) | 3 | 563 | 42.5 | 5.3 | 35.5 | 38 | 41 | 47 | 51 | 9 |
| classical — eval core (weighted) | 3 | 563 | 53.2 | 11.2 | 35.4 | 46.2 | 52.1 | 59.6 | 74.6 | 13.4 |
| classical — population | 3 | 30072 | 54.5 | 11.6 | 36.6 | 46.1 | 53.5 | 62.5 | 74.7 | 16.4 |
| LLM — eval core (weighted) | 4 | 562 | 41.8 | 4.9 | 33.5 | 38 | 41 | 46 | 50 | 8 |
| classical — eval core (weighted) | 4 | 562 | 50.2 | 11.2 | 34 | 41.8 | 48.2 | 57.6 | 70.2 | 15.8 |
| classical — population | 4 | 59181 | 51.4 | 11.8 | 33.8 | 42.9 | 50.2 | 59.1 | 72.7 | 16.2 |
| LLM — eval core (weighted) | 5 | 562 | 40.5 | 4.1 | 33.5 | 38 | 40 | 42 | 49 | 4 |
| classical — eval core (weighted) | 5 | 562 | 47.8 | 11.4 | 30.2 | 39.5 | 46.5 | 55.4 | 69 | 15.9 |
| classical — population | 5 | 55317 | 48.6 | 11.3 | 31.6 | 40.5 | 47.7 | 55.6 | 69.2 | 15.1 |
| LLM — eval core (weighted) | 6 | 562 | 39.9 | 4.1 | 33.3 | 38 | 39 | 41 | 48 | 3 |
| classical — eval core (weighted) | 6 | 562 | 46.2 | 11.4 | 30.2 | 37.5 | 44.9 | 53.5 | 67.2 | 16 |
| classical — population | 6 | 92027 | 46.5 | 11.4 | 30.1 | 38.3 | 45.5 | 53.4 | 67.6 | 15.1 |
| LLM — eval core (weighted) | 7 | 562 | 38.7 | 3.8 | 33 | 37 | 39 | 40 | 45 | 3 |
| classical — eval core (weighted) | 7 | 562 | 43.4 | 11 | 28.6 | 35.6 | 42.1 | 49.6 | 64.7 | 14 |
| classical — population | 7 | 82985 | 43.9 | 11.1 | 27.9 | 36 | 42.9 | 50.6 | 64.2 | 14.7 |
| LLM — eval core (weighted) | 8 | 563 | 35.6 | 4 | 29 | 33 | 35.5 | 38 | 41 | 5 |
| classical — eval core (weighted) | 8 | 563 | 41.5 | 11 | 24.1 | 33.5 | 41.2 | 48 | 60.9 | 14.5 |
| classical — population | 8 | 61812 | 41.4 | 10.8 | 25.5 | 33.7 | 40.4 | 48 | 60.7 | 14.3 |

### Overlap between competitive environments

Share of tier t inside the interquartile range of tier t − 1; player-seasons above the median of tier t − 2.

| source | tier | share_in_iqr_of_tier_above | n_above_median_two_tiers_up | share_above_median_two_tiers_up |
|---|---|---|---|---|
| classical — population | 2 | 0.428 |  |  |
| classical — population | 3 | 0.49 | 6768 | 0.225 |
| classical — population | 4 | 0.46 | 19249 | 0.325 |
| classical — population | 5 | 0.492 | 16879 | 0.305 |
| classical — population | 6 | 0.477 | 31224 | 0.339 |
| classical — population | 7 | 0.487 | 27830 | 0.335 |
| classical — population | 8 | 0.485 | 20024 | 0.324 |
| classical — eval core (weighted) | 2 | 0.43 |  |  |
| classical — eval core (weighted) | 3 | 0.524 | 110 | 0.181 |
| classical — eval core (weighted) | 4 | 0.376 | 164 | 0.297 |
| classical — eval core (weighted) | 5 | 0.483 | 174 | 0.335 |
| classical — eval core (weighted) | 6 | 0.506 | 210 | 0.383 |
| classical — eval core (weighted) | 7 | 0.516 | 193 | 0.356 |
| classical — eval core (weighted) | 8 | 0.471 | 201 | 0.378 |
| LLM — eval core (weighted) | 2 | 0.723 |  |  |
| LLM — eval core (weighted) | 3 | 0.662 | 209 | 0.376 |
| LLM — eval core (weighted) | 4 | 0.686 | 208 | 0.363 |
| LLM — eval core (weighted) | 5 | 0.749 | 167 | 0.303 |
| LLM — eval core (weighted) | 6 | 0.612 | 137 | 0.241 |
| LLM — eval core (weighted) | 7 | 0.582 | 137 | 0.233 |
| LLM — eval core (weighted) | 8 | 0.397 | 65 | 0.114 |

### Variance decomposition (descriptive, not a threshold)

η² = share of score variance between competitions (or competition × season, or tier); the rest is within-competition between players.

| source | scope | eta2_competition | eta2_competition_season | eta2_tier |
|---|---|---|---|---|
| classical — population | all | 0.243 | 0.247 | 0.191 |
| classical — population | DEF | 0.245 | 0.254 | 0.176 |
| classical — population | FWD | 0.297 | 0.309 | 0.215 |
| classical — population | GK | 0.129 | 0.173 | 0.101 |
| classical — population | MID | 0.324 | 0.333 | 0.245 |
| classical — eval core (weighted) | all | 0.253 | 0.477 | 0.179 |
| classical — eval core (weighted) | DEF | 0.301 | 0.707 | 0.166 |
| classical — eval core (weighted) | FWD | 0.387 | 0.765 | 0.217 |
| classical — eval core (weighted) | GK | 0.236 | 0.77 | 0.071 |
| classical — eval core (weighted) | MID | 0.388 | 0.769 | 0.23 |
| LLM — eval core (weighted) | all | 0.285 | 0.48 | 0.227 |
| LLM — eval core (weighted) | DEF | 0.436 | 0.755 | 0.332 |
| LLM — eval core (weighted) | FWD | 0.395 | 0.736 | 0.274 |
| LLM — eval core (weighted) | GK | 0.4 | 0.801 | 0.253 |
| LLM — eval core (weighted) | MID | 0.36 | 0.695 | 0.247 |

### League mean vs hand-assigned tier

- Classical, full population, 131 leagues: Spearman(league mean, tier) = **0.834**.
- 22 leagues with ≥ 60 evaluation observations: classical 0.839, LLM 0.839 (classical on the full population for the same leagues 0.910); agreement between the two approaches' league means ρ = 0.755.

Largest disagreements with the tier assignment (classical, full population — league mean minus the mean of league means in its tier):

| competition | tier | size | mean | tier_mean_of_leagues | dev_from_tier |
|---|---|---|---|---|---|
| Azeri Birinci Dasta | 8 | 1510 | 30.7 | 41 | -10.3 |
| Moldovan Super Liga | 6 | 1668 | 39 | 45.7 | -6.7 |
| Czech FNL | 6 | 3100 | 39.8 | 45.7 | -6 |
| Serbian Super Liga | 4 | 3765 | 46 | 51.4 | -5.4 |
| NB II | 7 | 3131 | 38.1 | 43.2 | -5.1 |
| Serbian Prva Liga | 7 | 2471 | 38.1 | 43.2 | -5.1 |
| Estonia Meistriliiga | 7 | 1878 | 38.2 | 43.2 | -5 |
| Romanian Liga II | 7 | 4035 | 38.5 | 43.2 | -4.7 |
| Greek Super League 2 | 6 | 2490 | 41 | 45.7 | -4.7 |
| Ukrainian Persha Liga | 7 | 2944 | 38.7 | 43.2 | -4.5 |
| Primera RFEF | 7 | 4238 | 49.5 | 43.2 | 6.2 |
| League Two | 7 | 5707 | 49 | 43.2 | 5.8 |
| League One | 6 | 5601 | 51.5 | 45.7 | 5.8 |
| Irish Premier Division | 8 | 1521 | 46.4 | 41 | 5.4 |
| Chilean Primera División | 6 | 3445 | 50.7 | 45.7 | 4.9 |
| Chinese Super League | 6 | 3323 | 50.1 | 45.7 | 4.3 |
| Guatemalan Liga Nacional | 8 | 2422 | 45.3 | 41 | 4.3 |
| 3. Liga | 6 | 4473 | 49.9 | 45.7 | 4.2 |
| Premier League | 1 | 4073 | 67.4 | 63.3 | 4.1 |
| J3 | 8 | 2703 | 45.1 | 41 | 4.1 |

Leagues with ≥ 60 evaluation observations:

| competition | tier | n | classical | llm | classical_pop | rank_tier | rank_classical | rank_llm |
|---|---|---|---|---|---|---|---|---|
| Premier League | 1 | 127 | 63.4 | 43.4 | 67.4 | 3 | 1 | 12 |
| La Liga | 1 | 178 | 63.3 | 46.4 | 63.2 | 3 | 2 | 2 |
| Bundesliga | 1 | 133 | 61.1 | 44.3 | 62.8 | 3 | 4 | 7 |
| Serie A | 1 | 135 | 61.6 | 46.6 | 62.3 | 3 | 3 | 1 |
| Ligue 1 | 1 | 138 | 59.9 | 45.8 | 60.7 | 3 | 5 | 3 |
| Championship | 2 | 154 | 57.6 | 45.6 | 57.9 | 8.5 | 7 | 4 |
| Brasileirão | 2 | 172 | 56.7 | 43.3 | 57.3 | 8.5 | 10 | 13 |
| Süper Lig | 2 | 110 | 52.6 | 44 | 56.9 | 8.5 | 16 | 9 |
| Belgian Pro League | 2 | 88 | 57.5 | 44.5 | 56 | 8.5 | 8 | 6 |
| Eredivisie | 2 | 81 | 57.3 | 44 | 55.6 | 8.5 | 9 | 10 |
| Primeira Liga | 2 | 110 | 53.8 | 44.7 | 55.5 | 8.5 | 15 | 5 |
| Liga MX | 3 | 74 | 58.4 | 43.2 | 57.9 | 15 | 6 | 14 |
| La Liga 2 | 3 | 127 | 55.2 | 43 | 55.7 | 15 | 11 | 16 |
| MLS | 3 | 131 | 54.3 | 44 | 55.3 | 15 | 13 | 8 |
| Swiss Super League | 3 | 65 | 54.9 | 43.9 | 54.2 | 15 | 12 | 11 |
| Argentina LPF | 3 | 98 | 50.9 | 41.1 | 54.1 | 15 | 18 | 19 |
| Scottish Premiership | 3 | 67 | 51.7 | 42.3 | 52.7 | 15 | 17 | 18 |
| Greek Super League | 3 | 83 | 50.8 | 42.9 | 52.6 | 15 | 19 | 17 |
| Serie B | 4 | 61 | 54.1 | 43 | 52.6 | 19 | 14 | 15 |
| Brazil Serie B | 5 | 69 | 50 | 40 | 50.9 | 20 | 20 | 21 |
| Serie C | 6 | 98 | 47.3 | 40.2 | 46.3 | 21 | 21 | 20 |
| Segunda RFEF | 8 | 97 | 43.8 | 36.7 | 43.8 | 22 | 22 | 22 |

Figures: `4.2/fig_4_2_density_by_tier.png`, `4.2/fig_4_2_box_by_position.png`, `4.2/fig_4_2_ridgeline_leagues.png`.

**Reading.** Positional distributions are not evidence of cross-position comparability (the scale is defined within position). No particular distribution or degree of tier separation is required.

- **η² by competition × season on the evaluation core is inflated by sparse cells** (most core cells hold 1–3 observations, so between-cell variance absorbs individual variance); the population figure (classical) and the by-competition figures are the interpretable ones.
- **The LLM scores cluster on a few typical values** (see the density and ridgeline figures): the main peak is near 39 in every tier; tiers 1-4 have a second peak near 50 and tiers 7-8 a smaller one near 33, that is, one typical value inside each verbal band. This is the compression flagged in the pilot (L18/L19).

---

## §9.3 Relationship with market value  (step 4.5)

`mv_end_eur` only (never `mv_start_eur`). Coverage on the scoreable population: **77.3%** (documented 77.6% — gate PASSED). Every figure below is on valued rows only.

| tier | population_coverage | eval_core_coverage |
|---|---|---|
| 1 | 0.991 | 0.989 |
| 2 | 0.946 | 0.943 |
| 3 | 0.926 | 0.92 |
| 4 | 0.919 | 0.897 |
| 5 | 0.797 | 0.817 |
| 6 | 0.816 | 0.806 |
| 7 | 0.715 | 0.717 |
| 8 | 0.405 | 0.439 |
| all | 0.773 | 0.816 |

### 1. Market value across tiers (population, valued rows, €)

| tier | count | 25% | 50% | 75% |
|---|---|---|---|---|
| 1 | 20285 | 2,500,000 | 6,000,000 | 15,000,000 |
| 2 | 24274 | 600000 | 1,200,000 | 3,000,000 |
| 3 | 27857 | 400000 | 750000 | 1,500,000 |
| 4 | 54396 | 300000 | 500000 | 900000 |
| 5 | 44087 | 200000 | 300000 | 500000 |
| 6 | 75105 | 150000 | 200000 | 350000 |
| 7 | 59330 | 100000 | 150000 | 250000 |
| 8 | 25066 | 50000 | 100000 | 150000 |

Per-league medians: `MV_BY_LEAGUE.csv`.

### 2. Score by market-value band (evaluation core, medians)

| band | mv_band | n | classical_median | llm_median |
|---|---|---|---|---|
| T1-2 | <0.1M | 4 | 39.8 | 48 |
| T1-2 | 0.1-0.5M | 105 | 46.6 | 41 |
| T1-2 | 0.5-2M | 344 | 52.7 | 41 |
| T1-2 | 2-10M | 433 | 61.4 | 43 |
| T1-2 | >=10M | 202 | 69.2 | 47.5 |
| T3-4 | <0.1M | 17 | 44.9 | 39 |
| T3-4 | 0.1-0.5M | 470 | 45.8 | 40 |
| T3-4 | 0.5-2M | 396 | 53.2 | 42 |
| T3-4 | 2-10M | 131 | 59.3 | 44 |
| T3-4 | >=10M | 8 | 69.5 | 49 |
| T5-6 | <0.1M | 72 | 36.8 | 38 |
| T5-6 | 0.1-0.5M | 665 | 44.8 | 40 |
| T5-6 | 0.5-2M | 166 | 53.1 | 40 |
| T5-6 | 2-10M | 8 | 54.2 | 43.5 |
| T5-6 | >=10M | 1 | 62 | 45 |
| T7-8 | <0.1M | 208 | 38.2 | 38 |
| T7-8 | 0.1-0.5M | 431 | 43.8 | 39 |
| T7-8 | 0.5-2M | 10 | 48.4 | 39.5 |
| T7-8 | 2-10M | 1 | 49.2 | 33 |

### 3. Within competitive environments (Spearman score vs log mv, n-weighted mean over cells)

| sample | cells | classical | llm | n_cells | n_obs |
|---|---|---|---|---|---|
| classical — population | league × season × position (≥ 8) | 0.392 |  | 4563 | 328857 |
| both — eval core | league × season × position (≥ 8) |  |  | 0 | 0 |
| both — eval core | league × position (≥ 8) — supplementary | 0.393 | 0.395 | 154 | 2425 |

### 4. Across leagues and tiers, positions and ages (evaluation core; bootstrap 10,000; Holm within family; LLM also attenuation-corrected with reliability 0.920)

| family | scope | n | rho_classical | rho_classical_lo | rho_classical_hi | rho_llm | rho_llm_lo | rho_llm_hi | rho_llm_corrected | diff_llm_minus_classical | diff_lo | diff_hi | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | all | 3672 | 0.558 | 0.534 | 0.582 | 0.413 | 0.384 | 0.44 | 0.43 | -0.145 | -0.178 | -0.114 | 0 |
| band | T1-2 | 1088 | 0.481 | 0.43 | 0.527 | 0.211 | 0.155 | 0.268 | 0.22 | -0.269 | -0.332 | -0.204 | 0 |
| band | T3-4 | 1022 | 0.455 | 0.404 | 0.504 | 0.27 | 0.214 | 0.326 | 0.282 | -0.184 | -0.248 | -0.121 | 0 |
| band | T5-6 | 912 | 0.37 | 0.311 | 0.428 | 0.303 | 0.244 | 0.362 | 0.316 | -0.067 | -0.137 | 0.003 | 0.132 |
| band | T7-8 | 650 | 0.291 | 0.219 | 0.36 | 0.293 | 0.221 | 0.363 | 0.306 | 0.002 | -0.082 | 0.087 | 0.969 |
| position | GK | 747 | 0.414 | 0.35 | 0.474 | 0.477 | 0.413 | 0.538 | 0.498 | 0.063 | -0.012 | 0.135 | 0.2 |
| position | DEF | 974 | 0.549 | 0.502 | 0.593 | 0.549 | 0.499 | 0.596 | 0.572 | 0 | -0.055 | 0.054 | 1 |
| position | MID | 980 | 0.653 | 0.611 | 0.692 | 0.541 | 0.49 | 0.589 | 0.564 | -0.112 | -0.164 | -0.059 | 0 |
| position | FWD | 971 | 0.614 | 0.57 | 0.655 | 0.516 | 0.464 | 0.564 | 0.538 | -0.098 | -0.146 | -0.05 | 0 |
| age | <=21 | 457 | 0.597 | 0.527 | 0.659 | 0.457 | 0.379 | 0.528 | 0.477 | -0.14 | -0.225 | -0.054 | 0.004 |
| age | 22-25 | 1139 | 0.63 | 0.592 | 0.666 | 0.494 | 0.447 | 0.54 | 0.516 | -0.136 | -0.189 | -0.082 | 0 |
| age | 26-29 | 1087 | 0.563 | 0.517 | 0.606 | 0.367 | 0.312 | 0.419 | 0.382 | -0.196 | -0.256 | -0.137 | 0 |
| age | 30+ | 989 | 0.474 | 0.421 | 0.525 | 0.4 | 0.343 | 0.452 | 0.417 | -0.074 | -0.139 | -0.008 | 0.025 |

Classical on the full population: Spearman 0.525 overall; by tier:

| tier | classical_population_rho |
|---|---|
| 1 | 0.488 |
| 2 | 0.415 |
| 3 | 0.367 |
| 4 | 0.4 |
| 5 | 0.4 |
| 6 | 0.378 |
| 7 | 0.371 |
| 8 | 0.344 |

### 5. Same environment, market values differing ≥ 4×: does the higher-valued player score higher?

| sample | cells | ratio | classical | llm | n_pairs |
|---|---|---|---|---|---|
| classical — population | league × season × position | 4 | 0.741 |  | 3969179 |
| both — eval core | league × position (seasons pooled) | 4 | 0.743 | 0.705 | 8512 |

### 6–7. Catalogues

- Case 6 (score within 0.1 SD, same position and tier band, market value ≥ 10× apart): 784 qualifying pairs; the 25 largest ratios per approach are in `CASE6_SIMILAR_SCORE_DIFFERENT_MV.csv`.
- Case 7 (market value within 25%, largest score gaps): `CASE7_SIMILAR_MV_DIFFERENT_SCORE.csv`.

Figures: `4.5/fig_4_5_score_vs_mv.png`, `4.5/fig_4_5_score_by_mv_band.png`.

**Reading.** Overall on the evaluation core, Spearman with log market value is 0.558 (classical) and 0.413 (LLM), difference -0.145 [-0.178, -0.114]. A substantial but imperfect association is convergent validity; a near-perfect one would be a negative result. Disagreement cannot be adjudicated: market value reflects age, contract, nationality, league visibility and club wealth, and is not a professional-level measure.

---

## §9.4 Differentiation between professional performance levels  (step 4.3)

Raw ranking: equal-weight mean of the standardised position-core indicators (GK: Prevented goals per 90, Save rate, %, Exits per 90, Accurate passes, %, Accurate long passes, %; DEF: Defensive duels won, %, Aerial duels won, %, PAdj Interceptions, Accurate passes, %, Progressive passes per 90; MID: Progressive passes per 90, Passes to final third per 90, Accurate passes, %, xA per 90, Defensive duels won, %; FWD: Non-penalty goals per 90, xG per 90, xA per 90, Touches in box per 90, Offensive duels won, %), standardised within position on the evaluation core, ≥ 4 of 5 present. Computed once, applied identically to both.

Cell levels (core sample, one season per player): (league, season, position) ≥ 8 obs; (league, position) ≥ 15; tier × position ≥ 15; tier band × position ≥ 15. Flat = within-cell SD < 3 points (or < 0.2 within-position SD). tmb = mean score of the top third minus bottom third of the raw ranking (tmb_z in within-position SD units).

| level | scope | n_cells | n_obs | rho_classical | rho_llm | median_sd_classical | median_sd_llm | tmb_classical | tmb_llm | tmb_z_classical | tmb_z_llm | share_flat_classical | share_flat_llm | share_flat_z_classical | share_flat_z_llm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| league_pos | all | 75 | 1785 | 0.614 | 0.425 | 10.787 | 4.827 | 15.351 | 4.91 | 1.163 | 0.913 | 0 | 0.133 | 0 | 0 |
| league_pos | T1-2 | 42 | 1101 | 0.625 | 0.448 | 11.801 | 5.68 | 16.11 | 5.968 | 1.216 | 1.1 | 0 | 0.024 | 0 | 0 |
| league_pos | T3-4 | 21 | 447 | 0.575 | 0.358 | 10.496 | 4.472 | 13.358 | 3.395 | 1.023 | 0.647 | 0 | 0.048 | 0 | 0 |
| league_pos | T5-6 | 6 | 113 | 0.678 | 0.393 | 11.906 | 3.113 | 19.014 | 2.76 | 1.416 | 0.501 | 0 | 0.5 | 0 | 0 |
| league_pos | T7-8 | 6 | 124 | 0.598 | 0.485 | 9.201 | 2.708 | 12.458 | 2.937 | 0.967 | 0.588 | 0 | 0.833 | 0 | 0 |
| league_pos | GK | 15 | 312 | 0.399 | 0.557 | 15.944 | 6.642 | 14.259 | 9.244 | 0.925 | 1.327 | 0 | 0.067 | 0 | 0 |
| league_pos | DEF | 20 | 496 | 0.761 | 0.281 | 12.104 | 4.904 | 19.74 | 3.156 | 1.494 | 0.555 | 0 | 0.05 | 0 | 0 |
| league_pos | MID | 18 | 466 | 0.721 | 0.343 | 9.377 | 5.07 | 15.642 | 3.923 | 1.24 | 0.791 | 0 | 0.111 | 0 | 0 |
| league_pos | FWD | 22 | 511 | 0.505 | 0.557 | 10.2 | 3.963 | 11.492 | 4.866 | 0.918 | 1.12 | 0 | 0.273 | 0 | 0 |
| tier_pos | all | 32 | 4498 | 0.597 | 0.423 | 11.173 | 4.199 | 15.218 | 4.191 | 1.148 | 0.781 | 0 | 0.094 | 0 | 0 |
| tier_pos | T1-2 | 8 | 1126 | 0.619 | 0.457 | 11.639 | 5.868 | 16.735 | 6.279 | 1.26 | 1.154 | 0 | 0 | 0 | 0 |
| tier_pos | T3-4 | 8 | 1125 | 0.571 | 0.401 | 11.019 | 4.498 | 14.704 | 3.977 | 1.104 | 0.736 | 0 | 0 | 0 | 0 |
| tier_pos | T5-6 | 8 | 1124 | 0.614 | 0.48 | 11.206 | 3.67 | 15.545 | 3.904 | 1.177 | 0.733 | 0 | 0.125 | 0 | 0 |
| tier_pos | T7-8 | 8 | 1123 | 0.582 | 0.353 | 11.043 | 3.21 | 13.883 | 2.6 | 1.049 | 0.499 | 0 | 0.25 | 0 | 0 |
| tier_pos | GK | 8 | 900 | 0.449 | 0.516 | 15.389 | 5.409 | 14.897 | 6.851 | 0.966 | 0.983 | 0 | 0 | 0 | 0 |
| tier_pos | DEF | 8 | 1200 | 0.708 | 0.269 | 11.702 | 4.089 | 18.242 | 2.805 | 1.38 | 0.494 | 0 | 0.125 | 0 | 0 |
| tier_pos | MID | 8 | 1198 | 0.719 | 0.35 | 10.547 | 3.804 | 16.821 | 3.256 | 1.333 | 0.656 | 0 | 0.125 | 0 | 0 |
| tier_pos | FWD | 8 | 1200 | 0.473 | 0.58 | 10.444 | 3.457 | 10.833 | 4.516 | 0.865 | 1.04 | 0 | 0.125 | 0 | 0 |
| band_pos | all | 16 | 4498 | 0.59 | 0.409 | 11.342 | 4.465 | 15.343 | 4.283 | 1.158 | 0.796 | 0 | 0.062 | 0 | 0 |
| band_pos | T1-2 | 4 | 1126 | 0.61 | 0.46 | 12.025 | 6.151 | 17.045 | 6.567 | 1.288 | 1.21 | 0 | 0 | 0 | 0 |
| band_pos | T3-4 | 4 | 1125 | 0.56 | 0.403 | 10.917 | 4.465 | 14.374 | 4.016 | 1.082 | 0.744 | 0 | 0 | 0 | 0 |
| band_pos | T5-6 | 4 | 1124 | 0.61 | 0.47 | 11.236 | 3.658 | 15.648 | 3.823 | 1.184 | 0.719 | 0 | 0.25 | 0 | 0 |
| band_pos | T7-8 | 4 | 1123 | 0.578 | 0.303 | 11.129 | 3.597 | 14.301 | 2.719 | 1.079 | 0.512 | 0 | 0 | 0 | 0 |
| band_pos | GK | 4 | 900 | 0.449 | 0.503 | 15.129 | 5.584 | 14.586 | 7.159 | 0.946 | 1.028 | 0 | 0 | 0 | 0 |
| band_pos | DEF | 4 | 1200 | 0.697 | 0.257 | 11.781 | 4.179 | 18.351 | 2.768 | 1.389 | 0.487 | 0 | 0 | 0 | 0 |
| band_pos | MID | 4 | 1198 | 0.706 | 0.336 | 10.643 | 3.944 | 17.116 | 3.312 | 1.357 | 0.668 | 0 | 0 | 0 | 0 |
| band_pos | FWD | 4 | 1200 | 0.471 | 0.565 | 10.243 | 3.732 | 11.132 | 4.609 | 0.889 | 1.061 | 0 | 0.25 | 0 | 0 |

### Paired difference in within-cell Spearman, LLM − classical (tier × position cells)

Bootstrap 10,000 (observations resampled within cells; one season per player, so player-clustered); Holm within the band and position families.

| scope | n_cells | diff | lo | hi | p_boot | family | p_holm |
|---|---|---|---|---|---|---|---|
| all | 32 | -0.174 | -0.199 | -0.147 | 0 | all | 0 |
| T1-2 | 8 | -0.162 | -0.208 | -0.114 | 0 | band | 0 |
| T3-4 | 8 | -0.17 | -0.221 | -0.117 | 0 | band | 0 |
| T5-6 | 8 | -0.134 | -0.182 | -0.085 | 0 | band | 0 |
| T7-8 | 8 | -0.229 | -0.283 | -0.174 | 0 | band | 0 |
| GK | 8 | 0.067 | 0.004 | 0.128 | 0.036 | position | 0.036 |
| DEF | 8 | -0.438 | -0.489 | -0.383 | 0 | position | 0 |
| MID | 8 | -0.37 | -0.416 | -0.321 | 0 | position | 0 |
| FWD | 8 | 0.106 | 0.061 | 0.151 | 0 | position | 0 |

### Professional interpretability of large gaps

For each tier band × position, the 5 within-cell pairs with the largest score gap per approach, with the five core metrics of both players (`INTERPRETABLE_PAIRS.csv`). Share of these pairs in which the higher-scored player also has the higher raw composite: classical 1.00, LLM 0.90.

Figures: `4.3/fig_4_3_score_vs_raw_decile.png`, `4.3/fig_4_3_cell_spread.png`.

**Reading.** Construct coherence, not independent validation: the raw metrics are inputs to both indices, so agreement is expected and its absence would be the informative outcome.

---

## §9.5 Professional development over time  (step 4.4)

300 trajectories, 1,134 consecutive-season changes (260 with a league change).

### 1. Change distribution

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

### 2. Decomposition of change (Shapley R² of Δscore on Δraw composite and environment change)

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

### 3. Age profile (mean change by age band of the second season)

| age_band | n | d_classical | d_llm | dz_classical | dz_llm | d_raw |
|---|---|---|---|---|---|---|
| <=21 | 64 | 2.39 | 1.38 | 0.17 | 0.25 | 0.09 |
| 22-25 | 319 | 0.68 | 0.99 | 0.05 | 0.18 | -0.03 |
| 26-29 | 324 | -0.12 | 0.14 | -0.01 | 0.02 | -0.02 |
| 30+ | 427 | -0.93 | -0.49 | -0.07 | -0.1 | -0.03 |

### 4. Large changes

> 15 points (or > 1 within-position SD) with |Δ raw composite| < 0.5 and no league change = unexplained.

| approach | share_gt15 | n_gt15 | share_gt15_unexplained | n_gt15_unexplained | share_gt1sd | share_gt1sd_unexplained | n_gt1sd_unexplained |
|---|---|---|---|---|---|---|---|
| classical | 0.207 | 235 | 0.075 | 85 | 0.24 | 0.089 | 101 |
| llm | 0.019 | 22 | 0.005 | 6 | 0.371 | 0.17 | 193 |

### 5. League changes

| approach | n_moves | mean_abs_dz_move | mean_abs_dz_stay | corr_dz_with_d_tier_move | corr_dz_with_d_raw_move | mean_d_up_moves | mean_d_down_moves |
|---|---|---|---|---|---|---|---|
| classical | 260 | 0.781 | 0.661 | -0.029 | 0.53 | 0.43 | 0.977 |
| llm | 260 | 1.007 | 0.79 | -0.235 | 0.169 | 2.226 | -1.207 |

### 6. Agreement on trajectory shape

- pooled Spearman of season-to-season changes: **0.273**
- per-trajectory Spearman (≥ 3 changes, n = 300): median 0.40, IQR -0.40 to 0.80
- sign agreement of changes: 0.55

Figures: `4.4/fig_4_4_trajectories.png` (24 cases by strata), `4.4/fig_4_4_change_and_age.png`.

**Reading.** Not assumed: stability, age-driven improvement or decline, unchanged scores after a move. No individual trajectory can be shown correct; segments of 4–5 seasons are not career arcs.

---

## §9.6 Exceptional-player recognition (supplementary)  (step 4.6)

**Supplementary only.** Three global lists (Ballon d'Or incl. Yashin, FIFPRO World 11, European Golden Shoe); award season = award year − 1 (Golden Shoe: season start; FIFPRO: mapped season where given). A sanity check at the extreme upper end of tiers 1–2 that says nothing about the rest of the scale; not validation.

### Summary

| award | rows | matched_pid | scored_classical | cl_median_pct_pos_season | cl_share_top10 | cl_share_top1 | cl_median_pct_t1_regulars | cl_share_top25_t1_regulars | in_eval_sample | eval_median_pct_classical | eval_median_pct_llm | eval_share_top10_classical | eval_share_top10_llm | eval_llm_recognised |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ballon_dor | 324 | 302 | 280 | 99.628 | 0.936 | 0.693 | 90.193 | 0.761 | 13 | 99.75 | 99.25 | 1 | 1 | 0 |
| fifpro_world_11 | 122 | 117 | 101 | 99.833 | 0.911 | 0.743 | 95.122 | 0.822 | 5 | 99.5 | 99.25 | 1 | 1 | 0 |
| golden_shoe | 111 | 106 | 106 | 99.047 | 0.953 | 0.509 | 80.959 | 0.538 | 4 | 97.458 | 98.458 | 1 | 0.75 | 1 |
| yashin | 24 | 18 | 18 | 84.28 | 0.5 | 0.167 | 44.874 | 0.333 | 2 | 71.111 | 88.222 | 0.5 | 0.5 | 0 |

- `cl_*`: classical index on the full population — percentile within position × season, and among tier-1 regulars (≥ 1,800 min) of the same position and season.
- `eval_*`: both indices for award rows that fall in the evaluation sample — percentile within position across the evaluation core.

### Award rows in the evaluation sample

| award | edition | rank | player | season | position_group | tier | eval_classical | eval_pct_classical | eval_llm | eval_pct_llm | llm_recognised | pct_pos_season |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ballon_dor | 2016 | 20 | Diego Godín | 2015 | DEF | 1 | 73.1 | 93.9 | 51 | 92.8 | False | 92.6 |
| ballon_dor | 2017 | 1 | Cristiano Ronaldo | 2016 | FWD | 1 | 83.7 | 99.5 | 62 | 100 | False | 99.8 |
| ballon_dor | 2019 | 4 | Sadio Mané | 2018 | FWD | 1 | 86 | 99.8 | 45 | 97.2 | False | 99.9 |
| ballon_dor | 2019 | 26 | Georginio Wijnaldum | 2018 | MID | 1 | 79.8 | 98.9 | 54 | 98.6 | False | 99.4 |
| ballon_dor | 2022 | 8 | Vinícius Júnior | 2021 | FWD | 1 | 98.4 | 100 | 53.5 | 99.8 | False | 100 |
| ballon_dor | 2022 | 25 | Darwin Núñez | 2021 | FWD | 2 | 79.6 | 98.3 | 48 | 98.4 | False | 99.4 |
| ballon_dor | 2023 | 6 | Vinícius Júnior | 2022 | FWD | 1 | 82 | 99.1 | 42 | 93.7 | False | 99.5 |
| ballon_dor | 2023 | 17 | Khvicha Kvaratskhelia | 2022 | FWD | 1 | 96.7 | 100 | 60 | 99.9 | False | 100 |
| ballon_dor | 2024 | 2 | Vinícius Júnior | 2023 | FWD | 1 | 87.6 | 99.8 | 60 | 99.9 | False | 99.9 |
| ballon_dor | 2025 | 11 | Pedri | 2024 | MID | 1 | 94.7 | 100 | 55 | 99.2 | False | 100 |
| ballon_dor | 2025 | 16 | Vinícius Júnior | 2024 | FWD | 1 | 84.8 | 99.6 | 52 | 99.6 | False | 99.8 |
| ballon_dor | 2026 |  | Bruno Fernandes | 2025 | MID | 1 | 89.1 | 99.9 | 52 | 97.5 | False | 99.9 |
| ballon_dor | 2026 |  | Vinícius Júnior | 2025 | FWD | 1 | 86.1 | 99.8 | 50 | 99.3 | False | 99.9 |
| fifpro_world_11 | 2016 |  | Dani Alves | 2015 | DEF | 1 | 80 | 99 | 55 | 97.7 | False | 97.8 |
| fifpro_world_11 | 2017 |  | Cristiano Ronaldo | 2016 | FWD | 1 | 83.7 | 99.5 | 62 | 100 | False | 99.8 |
| fifpro_world_11 | 2023 |  | Vinícius Júnior | 2022 | FWD | 1 | 82 | 99.1 | 42 | 93.7 | False | 99.5 |
| fifpro_world_11 | 2024 |  | Vinícius Júnior | 2023 | FWD | 1 | 87.6 | 99.8 | 60 | 99.9 | False | 99.9 |
| fifpro_world_11 | 2025 |  | Pedri | 2024 | MID | 1 | 94.7 | 100 | 55 | 99.2 | False | 100 |
| golden_shoe | 2016 | 10 | Cristiano Ronaldo | 2016 | FWD | 1 | 83.7 | 99.5 | 62 | 100 | False | 99.8 |
| golden_shoe | 2018 | 6 | Sadio Mané | 2018 | FWD | 1 | 86 | 99.8 | 45 | 97.2 | False | 99.9 |
| golden_shoe | 2021 | 5 | Wissam Ben Yedder | 2021 | FWD | 1 | 71.3 | 94.4 | 52.5 | 99.8 | True | 97.6 |
| golden_shoe | 2025 | 6 | Igor Thiago | 2025 | FWD | 1 | 73.5 | 95.4 | 39 | 78 | False | 98.3 |
| yashin | 2021 | 2 | Édouard Mendy | 2020 | GK | 1 | 39.9 | 44.2 | 50 | 84 | False | 51 |
| yashin | 2024 | 3 | Andriy Lunin | 2023 | GK | 1 | 81.6 | 98 | 54 | 92.4 | False | 97.7 |

Full rows: `AWARD_ROWS.csv`.

---

## §9.7 Comparing the two approaches  (step 5.1)

Shared evaluation observations: 5,633 complete pairs (core 4,499 + trajectory 1,134). Bootstrap 10,000 resamples clustered by player; Holm within families; results exploratory. **Agreement between the approaches is not evidence that either is correct.**

### Agreement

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

### Bland–Altman (raw 0–100, no alignment; and within-position z-scale)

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

### Equivalence (TOST) on standardised differences, margin ±0.2 SD, by tier band × position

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

### Paired between-approach differences from the analyses (95% CI)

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

### Disagreement catalogue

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

Figures: `5.1/fig_5_1_bland_altman.png`, `5.1/fig_5_1_scatter.png`.

---

## Supplementary results (post-hoc)  (step 4.7)

Headline results with and without goalkeepers, tier reliance by configuration, recognition, goalkeeper scores by league and reference-rating descriptives. `agreement` = Spearman between indices [95% CI, 10,000 player-clustered resamples]; suffix `_w` = weighted core, `_unw` = unweighted full sample.

```json
{
 "all": {
  "n_all": 5633,
  "n_core": 4500,
  "agreement_all": [
   0.4733889357559952,
   0.4506344175427495,
   0.4954014341893634
  ],
  "agreement_core": [
   0.4712065697475954,
   0.44752291302866865,
   0.4943051169259705
  ],
  "mean_w_classical": 47.59975466373565,
  "sd_w_classical": 12.415778293685605,
  "mean_unw_classical": 50.229908508078104,
  "sd_unw_classical": 13.594358245821816,
  "eta2_tier_w_classical": 0.17865176732113863,
  "within_cell_rho_classical": 0.5965618403011874,
  "mv_rho_classical": 0.557973277506277,
  "mean_w_llm": 40.07991971103263,
  "sd_w_llm": 5.2525278108811735,
  "mean_unw_llm": 41.325789847355345,
  "sd_unw_llm": 6.184134748488509,
  "eta2_tier_w_llm": 0.22720902742320048,
  "within_cell_rho_llm": 0.42292592659037154,
  "mv_rho_llm": 0.41265006565939294
 },
 "without_GK": {
  "n_all": 4460,
  "n_core": 3600,
  "agreement_all": [
   0.5288709031236595,
   0.504339828197592,
   0.5523189465470629
  ],
  "agreement_core": [
   0.5321536593631355,
   0.5080724181845707,
   0.5555281798993281
  ],
  "mean_w_classical": 47.872014669584864,
  "sd_w_classical": 12.151528337672568,
  "mean_unw_classical": 50.917343862399356,
  "sd_unw_classical": 12.838092550341692,
  "eta2_tier_w_classical": 0.1963456446016929,
  "within_cell_rho_classical": 0.6333596963220918,
  "mv_rho_classical": 0.6006762957255791,
  "mean_w_llm": 39.899875769018784,
  "sd_w_llm": 5.122454805753203,
  "mean_unw_llm": 40.626569506726455,
  "sd_unw_llm": 5.73740029712256,
  "eta2_tier_w_llm": 0.2312242663783984,
  "within_cell_rho_llm": 0.3995474711524662,
  "mv_rho_llm": 0.43664837577293053
 },
 "GK_only": {
  "n_all": 1173,
  "n_core": 900,
  "agreement_all": [
   0.49564831085403177,
   0.44700763477151506,
   0.5414669084890602
  ],
  "agreement_core": [
   0.48207266392161563,
   0.4290104724076824,
   0.5326451388527148
  ],
  "mean_w_classical": 44.42618719990047,
  "sd_w_classical": 14.79487018783796,
  "mean_unw_classical": 47.61613043452924,
  "sd_unw_classical": 15.886541322355788,
  "eta2_tier_w_classical": 0.07073724516108618,
  "within_cell_rho_classical": 0.4494521892309503,
  "mv_rho_classical": 0.4142071267262514,
  "mean_w_llm": 42.17858122634986,
  "sd_w_llm": 6.207831249341104,
  "mean_unw_llm": 43.98211243611584,
  "sd_unw_llm": 7.042746376430626,
  "eta2_tier_w_llm": 0.2528171824639351,
  "within_cell_rho_llm": 0.5163877962187975,
  "mv_rho_llm": 0.47730052674995593
 },
 "eta2_tier_by_configuration": {
  "baseline": 0.27608473695222385,
  "E1": 0.3384887387551633,
  "E1_version1": 0.3197379488458813,
  "E2": 0.1543246283618776,
  "classical_same_rows": 0.24455934568904714
 },
 "recognition": {
  "believes": 0.027156549520766772,
  "believes_n": 153,
  "believes_t1": 0.1729957805907173,
  "correct": 0.003727369542066028,
  "correct_n": 21,
  "correct_t1": 0.02250351617440225,
  "resid_believed": 2.3999698590044694,
  "resid_correct": 5.104265380286047,
  "rho_with_without_believed": [
   0.4733889357559953,
   0.46352808703205695
  ]
 },
 "gk_population": {
  "eta2_competition": 0.12930099012093885,
  "eta2_tier": 0.10103695349765936,
  "uzbek": 39.56091396757759,
  "min_league": [
   "K4 League",
   34.656326831773455
  ],
  "max_league": [
   "Bundesliga",
   58.11005141235144
  ],
  "tier_means": [
   55.8,
   51.4,
   53.8,
   50.3,
   43.4,
   44.2,
   42.1,
   39.7
  ],
  "n_ge90": 27
 },
 "reference_ratings": {
  "n": 96,
  "r2_tier": 0.7368146486514685,
  "r2_slot": 0.049466260629140724,
  "r2_tier_slot": 0.7862809092806093
 },
 "llm_shape": {
  "top_single_pass_values": {
   "38.0": 0.248,
   "40.0": 0.195,
   "42.0": 0.111,
   "33.0": 0.101,
   "50.0": 0.092,
   "48.0": 0.037
  },
  "share_35_50": 0.798,
  "iqr_unw": [
   38.0,
   44.0
  ],
  "hist_by_tier": {
   "1": [
    0,
    1,
    1,
    3,
    30,
    36,
    166,
    55,
    43,
    32,
    90,
    43,
    33,
    17,
    10,
    1,
    2,
    0
   ],
   "2": [
    0,
    0,
    0,
    4,
    25,
    32,
    149,
    100,
    39,
    53,
    115,
    29,
    13,
    3,
    1,
    0,
    0,
    0
   ],
   "3": [
    0,
    0,
    0,
    1,
    25,
    50,
    186,
    92,
    59,
    59,
    76,
    11,
    3,
    1,
    0,
    0,
    0,
    0
   ],
   "4": [
    0,
    1,
    0,
    6,
    32,
    39,
    188,
    109,
    59,
    58,
    66,
    2,
    0,
    1,
    1,
    0,
    0,
    0
   ],
   "5": [
    0,
    0,
    0,
    5,
    41,
    49,
    229,
    124,
    54,
    33,
    24,
    2,
    1,
    0,
    0,
    0,
    0,
    0
   ],
   "6": [
    0,
    1,
    1,
    7,
    45,
    68,
    238,
    109,
    45,
    28,
    18,
    1,
    1,
    0,
    0,
    0,
    0,
    0
   ],
   "7": [
    0,
    0,
    3,
    15,
    81,
    54,
    274,
    77,
    26,
    13,
    16,
    3,
    0,
    0,
    0,
    0,
    0,
    0
   ],
   "8": [
    7,
    5,
    14,
    55,
    164,
    102,
    183,
    19,
    7,
    6,
    0,
    1,
    0,
    0,
    0,
    0,
    0,
    0
   ]
  }
 },
 "award_columns": [
  "award",
  "edition",
  "rank",
  "player",
  "wyscout_id",
  "season",
  "pid",
  "position_group",
  "tier",
  "classical_score",
  "pct_pos_season",
  "pct_t1_regulars",
  "in_eval",
  "eval_llm",
  "eval_pct_llm",
  "eval_classical",
  "eval_pct_classical",
  "llm_recognised"
 ]
}
```
