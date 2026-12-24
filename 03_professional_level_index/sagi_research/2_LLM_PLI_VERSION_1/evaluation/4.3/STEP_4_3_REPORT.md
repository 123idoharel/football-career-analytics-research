# Step 4.3 — differentiation between performance levels (§9.4)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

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

## Paired difference in within-cell Spearman, LLM − classical (tier × position cells)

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

## Professional interpretability of large gaps

For each tier band × position, the 5 within-cell pairs with the largest score gap per approach, with the five core metrics of both players (`INTERPRETABLE_PAIRS.csv`). Share of these pairs in which the higher-scored player also has the higher raw composite: classical 1.00, LLM 0.90.

Figures: `fig_4_3_score_vs_raw_decile.png`, `fig_4_3_cell_spread.png`.

**Reading.** Construct coherence, not independent validation: the raw metrics are inputs to both indices, so agreement is expected and its absence would be the informative outcome.