# Step 4.2 — score distributions (§9.2)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

Population-level rows for the evaluation core use the §8.6 weights. Differences between the two approaches are reported **without alignment** — the two scales are separately calibrated.

## Overall

| source | group | n | mean | sd | p5 | p25 | median | p75 | p95 | iqr |
|---|---|---|---|---|---|---|---|---|---|---|
| classical — population | all | 427506 | 48.2 | 12.6 | 30.1 | 39 | 47 | 56 | 71.1 | 17 |
| classical — eval core (weighted) | all | 4500 | 47.6 | 12.4 | 29.7 | 38.7 | 46.3 | 55.2 | 70 | 16.5 |
| LLM — eval core (weighted) | all | 4500 | 40.1 | 5.3 | 33 | 38 | 39 | 42 | 50 | 4 |

## By position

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

## By tier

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

## Overlap between competitive environments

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

## Variance decomposition (descriptive, not a threshold)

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

## League mean vs hand-assigned tier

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

Figures: `fig_4_2_density_by_tier.png`, `fig_4_2_box_by_position.png`, `fig_4_2_ridgeline_leagues.png`.

**Reading.** Positional distributions are not evidence of cross-position comparability (the scale is defined within position). No particular distribution or degree of tier separation is required.

- **η² by competition × season on the evaluation core is inflated by sparse cells** (most core cells hold 1–3 observations, so between-cell variance absorbs individual variance); the population figure (classical) and the by-competition figures are the interpretable ones.
- **The LLM scores cluster on a few typical values** (see the density and ridgeline figures): the main peak is near 39 in every tier; tiers 1-4 have a second peak near 50 and tiers 7-8 a smaller one near 33, that is, one typical value inside each verbal band. This is the compression flagged in the pilot (L18/L19).