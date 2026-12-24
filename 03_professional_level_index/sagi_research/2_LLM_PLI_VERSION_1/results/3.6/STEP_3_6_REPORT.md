# Step 3.6 — consistency, recognition, freeze

Configuration **baseline**, model `claude-haiku-5-5`. Frozen: `llm_sha256 24985fd1c654e52d…`

## §9.1a repeated assessment (250 evaluation observations × 5)

| subset | n | icc21 | mad | mean_sd | share_span_gt10 | mean_pairwise_spearman |
|---|---|---|---|---|---|---|
| all | 250 | 0.871 | 1.431 | 1.869 | 0.052 | 0.856 |
| pos DEF | 64 | 0.847 | 1.444 | 1.882 | 0.047 | 0.773 |
| pos FWD | 64 | 0.827 | 1.325 | 1.728 | 0.0 | 0.77 |
| pos GK | 62 | 0.829 | 1.938 | 2.525 | 0.161 | 0.83 |
| pos MID | 60 | 0.884 | 1.008 | 1.329 | 0.0 | 0.849 |
| tier 1-2 | 63 | 0.902 | 1.441 | 1.881 | 0.063 | 0.908 |
| tier 3-4 | 63 | 0.856 | 1.488 | 1.944 | 0.063 | 0.841 |
| tier 5-6 | 62 | 0.694 | 1.341 | 1.762 | 0.032 | 0.679 |
| tier 7-8 | 62 | 0.791 | 1.454 | 1.89 | 0.048 | 0.822 |

- Spearman between self-reported confidence and between-repeat SD: -0.096 (negative = higher confidence goes with smaller spread)

## §6.2 identity recognition (all evaluation observations, one probe each)

- model believes it recognises the player: 2.7% (153 of 5634)
- guess correct (surname match): 0.37% (21)
- by tier (believes / correct): T1 17%/2.3%; T2 2%/0.3%; T3 2%/0.1%; T4 0%/0.3%; T5 0%/0.0%; T6 0%/0.0%; T7 0%/0.0%; T8 0%/0.0%

Score residual vs the position × tier mean, by correct recognition (inflation check):

| llm_recognition_correct | count | mean |
|---|---|---|
| False | 5613 | -0.02 |
| True | 21 | 5.1 |

## Cost

- this step: $0.76