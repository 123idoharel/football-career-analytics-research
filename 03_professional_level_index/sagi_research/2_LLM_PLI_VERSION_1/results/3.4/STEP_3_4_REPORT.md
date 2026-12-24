# Step 3.4 — configuration selection (§6.6–6.7, rule L15)

1,200 configuration-development observations, two passes per configuration, model `claude-haiku-5-5`. Evaluation sample untouched; market value not used.

| index | icc | rho | nb | sd | iqr | flat_cells | n_cells | valid | econ | cost | beneficial_vs_baseline | rank_sum_among_candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 0.858 | 0.393 | 4.369 | 6.138 | 6.5 | 4.0 | 32.0 | 1.0 | 0.0 | 0.338 | None | 3.0 |
| E1 | 0.952 | 0.386 | 5.266 | 7.601 | 9.5 | 1.0 | 32.0 | 1.0 | 0.0 | 0.461 | False |  |
| E2 | 0.906 | 0.489 | 5.722 | 7.203 | 11.0 | 0.0 | 32.0 | 1.0 | 0.0 | 0.387 | False |  |

- icc: two-pass ICC(2,1) (§9.1a) · rho: mean within position × tier Spearman with the equal-weight raw core composite (§9.4) · nb: mean absolute score gap to the 10 nearest raw-metric neighbours (§9.1b) · flat_cells: cells with SD < 3

**Final configuration: baseline**