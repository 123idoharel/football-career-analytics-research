# Step 4.5 — relationship with market value (§9.3, strict protocol)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time. Market value read only after both freezes; no result here feeds back into either index.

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

## 1. Market value across tiers (population, valued rows, €)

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

## 2. Score by market-value band (evaluation core, medians)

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

## 3. Within competitive environments (Spearman score vs log mv, n-weighted mean over cells)

| sample | cells | classical | llm | n_cells | n_obs |
|---|---|---|---|---|---|
| classical — population | league × season × position (≥ 8) | 0.392 |  | 4563 | 328857 |
| both — eval core | league × season × position (≥ 8) |  |  | 0 | 0 |
| both — eval core | league × position (≥ 8) — supplementary | 0.393 | 0.395 | 154 | 2425 |

## 4. Across leagues and tiers, positions and ages (evaluation core; bootstrap 10,000; Holm within family; LLM also attenuation-corrected with reliability 0.920)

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

## 5. Same environment, market values differing ≥ 4×: does the higher-valued player score higher?

| sample | cells | ratio | classical | llm | n_pairs |
|---|---|---|---|---|---|
| classical — population | league × season × position | 4 | 0.741 |  | 3969179 |
| both — eval core | league × position (seasons pooled) | 4 | 0.743 | 0.705 | 8512 |

## 6–7. Catalogues

- Case 6 (score within 0.1 SD, same position and tier band, market value ≥ 10× apart): 784 qualifying pairs; the 25 largest ratios per approach are in `CASE6_SIMILAR_SCORE_DIFFERENT_MV.csv`.
- Case 7 (market value within 25%, largest score gaps): `CASE7_SIMILAR_MV_DIFFERENT_SCORE.csv`.

Figures: `fig_4_5_score_vs_mv.png`, `fig_4_5_score_by_mv_band.png`.

**Reading.** Overall on the evaluation core, Spearman with log market value is 0.558 (classical) and 0.413 (LLM), difference -0.145 [-0.178, -0.114]. A substantial but imperfect association is convergent validity; a near-perfect one would be a negative result. Disagreement cannot be adjudicated: market value reflects age, contract, nationality, league visibility and club wealth, and is not a professional-level measure.