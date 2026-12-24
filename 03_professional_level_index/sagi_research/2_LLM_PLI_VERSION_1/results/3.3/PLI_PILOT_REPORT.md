# PLI pilot report (step 3.3, §10.1)

A preliminary quality and feasibility check — not a research result. 400 pilot observations from the development partition; model `claude-haiku-5-5`, effort `medium`, prompt `v2-2026-12-20`; Message Batches API.

## Checks

| check | result | criterion | pass |
|---|---|---|---|
| 2 schema-valid JSON, first attempt | 100.0% of 2080 calls (refusals 0, max_tokens 0) | >= 95% | True |
| 3 scale use (baseline pass 1) | P5 33, P25 38, median 40, P75 46, P95 52; IQR 8 | descriptive; IQR < 10 is a diagnostic trigger | False |
| 4 repeatability (60 x 5) | MAD 1.41, mean pairwise Spearman 0.874, ICC 0.864, share span > 10 pts 3% | MAD <= 4.0 and Spearman >= 0.90 | False |
| 5 economic reasoning in output (keyword scan) | 0 of 2080 | 0 (plus manual review of 50) | True |
| 6 Haiku 5.5 vs Sonnet 5.5 (300) | Spearman 0.701; mean Haiku 41.6 vs Sonnet 47.5; ICC 0.541 | Spearman >= 0.90 | False |
| 7 tokens and cost | total $1.096 for 2080 calls; per Haiku baseline call $0.00014, output 279 tokens | measured | True |
| 8 reference block: 24 vs 8 profiles (200 x 2) | 24 refs: valid 100.0%, SD 7.2, IQR 8, 2-pass ICC 0.941, MAD 0.82; 8 refs: valid 100.0%, SD 7.4, IQR 9, 2-pass ICC 0.926, MAD 0.93 | keep 24 unless measurably worse | True |
| 9 two-pass ICC (400 baseline) | ICC(2,1) 0.885; Spearman-Brown for 2 passes 0.939 | >= 0.95 -> single pass | False |

Checks 1 (task interpretation) and 5 (manual part) are the reviewer's reading of `REASONING_REVIEW_SAMPLE.csv` — see the section below once completed.

## Baseline score by tier (pass 1)

| tier | count | mean | 25% | 50% | 75% |
|---|---|---|---|---|---|
| 1 | 52.0 | 46.7 | 40.0 | 49.0 | 52.0 |
| 2 | 52.0 | 43.9 | 40.0 | 42.0 | 50.0 |
| 3 | 51.0 | 44.4 | 40.0 | 42.0 | 50.0 |
| 4 | 49.0 | 42.3 | 38.0 | 40.0 | 48.0 |
| 5 | 49.0 | 40.3 | 38.0 | 40.0 | 42.0 |
| 6 | 49.0 | 40.1 | 38.0 | 40.0 | 42.0 |
| 7 | 49.0 | 38.7 | 36.0 | 38.0 | 40.0 |
| 8 | 49.0 | 35.0 | 33.0 | 36.0 | 38.0 |

## By positional group

| position_group | count | mean | 25% | 50% | 75% |
|---|---|---|---|---|---|
| DEF | 107.0 | 43.9 | 39.0 | 42.0 | 50.0 |
| FWD | 106.0 | 37.7 | 34.0 | 38.0 | 40.0 |
| GK | 80.0 | 43.9 | 38.0 | 42.0 | 50.0 |
| MID | 107.0 | 41.0 | 38.0 | 40.0 | 44.0 |

## Confidence vs between-pass SD (baseline)

| conf | count | mean |
|---|---|---|
| low | 15 | 0.92 |
| medium | 385 | 1.56 |

## Gate decision (2026-12-21)

Manual checks 1 (reasoning on-task) and 5 (no economic / identity reasoning) on `REASONING_REVIEW_SAMPLE.csv`: pass.
Failing checks: scale use, repeatability, Haiku–Sonnet agreement. Per researcher instruction (cheapest model) the main
runs keep **Haiku 5.5**, 2 passes, 24 references — deviation logged as L19. `GATE.json` written.
