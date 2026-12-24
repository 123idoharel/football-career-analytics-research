# Part 2: LLM PLI, version 1

**Status: final.** Frozen 2026-12-23, `llm_sha256 24985fd1…` ([`LLM_FREEZE.json`](results/LLM_FREEZE.json)). Version 2 ([part 3](../3_LLM_PLI_VERSION_2/README.md)) is being prepared because of the weaknesses found here.

## Final setup

| Setting | Value |
|---|---|
| Configuration | `baseline`: raw metrics only, **no reference players** and no percentiles |
| Model | `claude-haiku-5-5`, effort medium, prompt v2 |
| Calls | Two per player-season; the score is their mean |

Haiku was kept to save cost although three pilot checks failed: use of the scale, repeatability, and agreement with Sonnet (L19). Full log: [`LLM_DECISIONS.md`](LLM_DECISIONS.md).

[`PHASE3_SUMMARY.md`](PHASE3_SUMMARY.md) describes an **older** LLM version (E1, `eaee1a97…`) below its update box.

## How the samples were chosen

Details: [`PHASE1_REPORT.md`](samples/PHASE1_REPORT.md). Players in different samples never overlap.

| Sample | Player-seasons | From | Used for |
|---|---|---|---|
| Pilot | 400 | development | First quality check |
| Configuration | 1,200 | development | Choosing the setup |
| Evaluation | 5,634 (4,500 players) | evaluation | Final scores |

- **Evaluation core:** 4,500 players, one season each (900 GK and 1,200 each of DEF, MID, FWD), spread evenly over the eight tiers; no league above 25% of its tier. Weights bring it back to the population.
- **Longitudinal part:** 300 players followed for 4-5 seasons, which adds 1,134 player-seasons.
- Files: [`SAMPLE.parquet`](samples/SAMPLE.parquet) (evaluation) and [`DEV_SAMPLES.parquet`](samples/DEV_SAMPLES.parquet) (pilot and configuration).

## Prompt structure

- **System prompt:** scout role, what is measured, position group, 0-100 scale, how to read it, the eight tiers, input, task.
- **User message:** group, age, competition, season, tier, minutes, positions, then a table of raw metrics (21 for GK, 71 DEF, 71 MID, 68 FWD).
- **Answer (JSON):** score, confidence, reasoning, limiting factor. The score comes first.

| File | Content |
|---|---|
| [`01_CURRENT_PROMPT.md`](prompt_audit/01_CURRENT_PROMPT.md) | Exact system prompt, user template and answer format |
| [`02_EXAMPLE_REQUESTS.md`](prompt_audit/02_EXAMPLE_REQUESTS.md) | Eight real requests with answers |
| [`EXAMPLE_REQUEST.json`](prompt/EXAMPLE_REQUEST.json) | One complete request with its schema. New file, taken from the first line of `pli/llm_calls/evaluation/requests.jsonl` without its ID |
| [`prompts.py`](code/llm/prompts.py) | Code that builds the prompt |

## Configuration tests

1,200 player-seasons, two calls each ([report](results/3.4/STEP_3_4_REPORT.md)).

| Setup | Agreement of two calls (ICC) | Link with raw performance | Score gap between similar players (lower is better) |
|---|---|---|---|
| **Baseline** (selected) | 0.858 | 0.393 | 4.37 |
| E1: with 24 rated reference players | 0.952 | 0.386 | 5.27 |
| E2: with within-league percentiles | 0.906 | 0.489 | 5.72 |

The rule was fixed in advance (L15). The audit later showed that its third measure punishes any setup that uses more of the scale.

`reference_test/` holds the 96 reference players used in E1. They are **not** in the final version 1 prompt.

## Main results

- 11,268 calls, all valid, cost $1.58.
- Mean 41.3, SD 6.2, lowest 22, highest 70 (all 5,634 rows, unweighted).
- Five repeats of 250 player-seasons: ICC 0.871.
- The model named the right player in 0.37% of cases.

**Compared with the classical index** ([key findings](evaluation/5.2/KEY_FINDINGS.md)):

| Measure | Classical | LLM |
|---|---|---|
| Mean, SD (weighted core) | 47.6, 12.4 | 40.1, 5.3 |
| Link with raw performance, within position and tier | 0.60 | 0.42 |
| Correlation with market value, all players | 0.56 | 0.41 |
| Correlation with market value, average within positions | 0.57 | 0.52 |
| Score differences explained by tier | 0.18 | 0.23 |

The two indices correlate 0.47 (0.53 without goalkeepers). This is not a blind test: the first evaluation had been seen before both indices were frozen again (E17).

## Prompt audit

[`03_AUDIT_REPORT.md`](prompt_audit/03_AUDIT_REPORT.md) found three main causes of the low, narrow scores:

1. The model sees raw numbers without knowing what is normal.
2. It gives the score before the reasoning.
3. It does not follow the scale as written.

`04_PROPOSED_PROMPTS.md` holds early drafts, replaced by part 3.

## Folders and original paths

| Here | Content | Original |
|---|---|---|
| `LLM_DECISIONS.md`, `PHASE3_SUMMARY.md` | Decisions and summary | `PL_LLM_DEVELOPMENT_STEP/` |
| `EVAL_DECISIONS.md` | Evaluation decisions | `PL_EVALUATION_STEP/` |
| `code/llm/` | Prompt, API calls, steps 3.1-3.6 | `pli/llm/` |
| [`../1_CLASSICAL_PLI/code/evaluation/`](../1_CLASSICAL_PLI/code/evaluation/) | Evaluation. **Not duplicated here** — the ten files were byte-identical to part 1's copy, so one copy is kept, in part 1. The outputs of these scripts are in `evaluation/` below | `pli/evaluation/` |
| `samples/` | Samples | `pli/data/` |
| `reference_test/` | Reference players of test E1 | `pli/data/`, `PL_LLM_DEVELOPMENT_STEP/3.1/` |
| `results/` | Pilot 3.3, configuration 3.4, scores 3.5, consistency 3.6; **final scores: `PLI_LLM.parquet`** | `PL_LLM_DEVELOPMENT_STEP/` |
| `evaluation/4.1` to `5.2` | Comparison with the classical index | `PL_EVALUATION_STEP/` |
| `prompt_audit/` | Audit | `LLM_PROMPT_AUDIT/` |
| `PRIVATE_NAMES/` | Full results report, article, awards check, recognition test, reference player names | several, see the list |

Every single file: [`COPIED_FILES.csv`](COPIED_FILES.csv).

## Not copied

| Raw request and answer logs in `pli/llm_calls/` | Size |
|---|---|
| `evaluation` | 112 MB |
| `config_E1` | 58 MB |
| `consistency_probe` | 33 MB |
| `pilot_v2` | 29 MB |
| `pilot` | 26 MB |
| `config_E2` | 26 MB |
| `config_baseline` | 24 MB |

Also left out: older LLM versions (`_v1_archive*`), the first pilot (`3.3/pilot_v1`), Claude's provisional ratings, empty rating sheets, run logs, and the small extra run on ten top classical players (`pli/score_classical_top10.py`).
