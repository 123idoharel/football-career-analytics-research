# Step 4.6 — exceptional-player recognition (§9.6, supplementary)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

**Supplementary only.** Three global lists (Ballon d'Or incl. Yashin, FIFPRO World 11, European Golden Shoe); award season = award year − 1 (Golden Shoe: season start; FIFPRO: mapped season where given). A sanity check at the extreme upper end of tiers 1–2 that says nothing about the rest of the scale; not validation.

## Summary

| award | rows | matched_pid | scored_classical | cl_median_pct_pos_season | cl_share_top10 | cl_share_top1 | cl_median_pct_t1_regulars | cl_share_top25_t1_regulars | in_eval_sample | eval_median_pct_classical | eval_median_pct_llm | eval_share_top10_classical | eval_share_top10_llm | eval_llm_recognised |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ballon_dor | 324 | 302 | 280 | 99.628 | 0.936 | 0.693 | 90.193 | 0.761 | 13 | 99.75 | 99.25 | 1 | 1 | 0 |
| fifpro_world_11 | 122 | 117 | 101 | 99.833 | 0.911 | 0.743 | 95.122 | 0.822 | 5 | 99.5 | 99.25 | 1 | 1 | 0 |
| golden_shoe | 111 | 106 | 106 | 99.047 | 0.953 | 0.509 | 80.959 | 0.538 | 4 | 97.458 | 98.458 | 1 | 0.75 | 1 |
| yashin | 24 | 18 | 18 | 84.28 | 0.5 | 0.167 | 44.874 | 0.333 | 2 | 71.111 | 88.222 | 0.5 | 0.5 | 0 |

- `cl_*`: classical index on the full population — percentile within position × season, and among tier-1 regulars (≥ 1,800 min) of the same position and season.
- `eval_*`: both indices for award rows that fall in the evaluation sample — percentile within position across the evaluation core.

## Award rows in the evaluation sample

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