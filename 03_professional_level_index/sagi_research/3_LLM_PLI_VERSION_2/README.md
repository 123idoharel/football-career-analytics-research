# Part 3: LLM PLI, version 2 (current work)

> **Status when copied, 2026-12-24 about 14:15**
> - The prompt validation is **RUNNING. Results are pending**, so there are no version 2 scores yet.
> - The full scoring of the V3 sample is **NOT approved** and has not started.
> - Live results are written to `PL_LLM_VALIDATION_V3/` and `pli/llm_calls/v3_*`, not here.

## Final decisions so far

- V3 is the final evaluation sample (E20).
- Haiku 5.5, five calls per player-season, averaged.
- Percentiles by position × tier and by role × tier; no split into periods.
- Role priorities approved.
- No fixed score range per tier: 112 rated reference players show what the scale means.
- Validation approved with a $15 limit (E21).

Log: [`EVAL_DECISIONS.md`](EVAL_DECISIONS.md), entries E18-E21. **Some copied files still say "draft", "proposal" or "waiting for approval"; E20 and E21 are newer.**

## Sample V3

Report: [`SAMPLING_REPORT_V3.md`](sample_v3/SAMPLING_REPORT_V3.md).

| Dataset | Player-seasons | Players |
|---|---|---|
| Main sample | 5,117 | 5,117 |
| Extra seasons of four-season players | 3,786 | 1,262 |
| Ballon d'Or | 280 | 135 |
| **Total, duplicates merged** | **9,141** | **5,205** |

- **Main sample by position:** GK 1,103, DEF 1,343, MID 1,357, FWD 1,314. All 131 leagues are included.
- **More expensive players on purpose:** 95.2% have a known market value. Two weights correct for this: `weight_all` and `weight_valued`.
- **Flagged:** 943 calibration players and 95 players from the first study are in the main sample. Repeat the main results without them.
- `SCORING_KEYS_NO_NAMES.csv` is the only V3 file that may be used to select rows for the LLM.

## Prompt structure

- **System prompt:** scout role, what is measured, scale, tiers, how to read percentiles, what matters for each role, playing time, task, and all reference players of the position.
- **User message:** group, role, age, competition, tier, minutes, then metrics sorted into primary, secondary and context, each with its value and percentiles.
- **Answer (JSON):** role, environment, key indicators, strengths, weaknesses, data reliability, comparison with reference players, level range, **then** score and confidence.

| File in `prompt/` | Content |
|---|---|
| [`00_OVERVIEW.md`](prompt/00_OVERVIEW.md) | Setup, tokens, cost, validation plan |
| [`01_REVISED_SYSTEM_PROMPT.md`](prompt/01_REVISED_SYSTEM_PROMPT.md) | System prompts |
| [`02_USER_PROMPT_AND_OUTPUT.md`](prompt/02_USER_PROMPT_AND_OUTPUT.md) | User template and JSON schema |
| [`03_PERCENTILE_METHOD.md`](prompt/03_PERCENTILE_METHOD.md) | Percentiles |
| [`04_ROLE_PRIORITIES.md`](prompt/04_ROLE_PRIORITIES.md) | Ten roles and their metrics |
| [`05_EXAMPLE_REQUESTS.md`](prompt/05_EXAMPLE_REQUESTS.md) | Examples |
| [`06_REFERENCE_PLAYERS.md`](prompt/06_REFERENCE_PLAYERS.md) | Reference players |
| [`FULL_REQUESTS/`](prompt/FULL_REQUESTS/) | **One complete request per position** (`.md` to read, `.json` as sent) |
| [`VALIDATION_ONLY_NO_REFERENCES/`](prompt/VALIDATION_ONLY_NO_REFERENCES/) | Version B, for the validation only |

## Reference players

[`RATING_R1.xlsx`](reference_players/RATING_R1.xlsx) is the official set: **112 players** (28 GK, 28 DEF, 30 MID, 26 FWD) with anonymous codes. None is in V3. Every request contains all reference players of its position.

Known limits: tier alone explains 74% of their score differences, no example reaches 90, there is no wing-back, and the raters saw the names.

## Validation (running)

| Version | Content |
|---|---|
| P0 | Version 1 prompt |
| B | Revised prompt without reference players |
| C | B plus the 112 reference players |

| Stage | Calls |
|---|---|
| 1. Controlled pairs: change one thing, check the direction | 3,360 |
| 2. Comparison on 640 new players | 3,840 |
| 3. Hidden reference players | 672 |
| 4. Confirmation on 640 other players | 6,400 |
| **Total** | **14,272** |

- Only development players take part, never V3 players. A reference player is hidden from its own request.
- The selection rules were fixed before the first call. Average score, spread, classical scores, market value and awards are never used to choose. If nothing beats P0, P0 stays.
- [`SETUP.json`](validation/SETUP.json) locks the code, reference and player files by hash. [`validation/CODE/`](validation/CODE/) is the locked code.
- The full V3 run would be 45,705 calls with a $45 limit. It needs separate approval.

## Code

| File in `code/llm_revised/` | Purpose |
|---|---|
| `prompt.py` | Builds the prompt and answer format |
| `roles.py` | Roles and metric priorities |
| `reference.py` | Percentiles |
| `anchors.py` | Reads the reference players and stops if one is in V3 |
| `experiment.py` | Validation and full run. **`run` costs money; do not start it from a copy** |
| `add_top16_to_r1.py`, `replace_overlaps_in_r1.py` | Built the 112-player workbook |
| `select_references.py` | Helper functions; its own reference set is not used |

The first five are identical to `validation/CODE/`. `code/sample_v3/` builds V3, its report and the bias check. It needs `build_evaluation_sample_v2.py`, which contains names and is therefore in `PRIVATE_NAMES/code/`.

## Folders and original paths

| Here | Original |
|---|---|
| `EVAL_DECISIONS.md` | `PL_EVALUATION_STEP/` |
| `sample_v3/` | `PL_EVALUATION_SAMPLE_V3/`; the plan is from the project root |
| `prompt/` | `LLM_PROMPT_REVISION/` |
| `reference_players/` | `PL_LLM_DEVELOPMENT_STEP/3.1/` |
| `validation/` | `PL_LLM_VALIDATION_V3/` |
| `code/` | `pli/llm_revised/`, `pli/` |
| `PRIVATE_NAMES/` | `PL_EVALUATION_SAMPLE_V3/`, `REFERENCE_PLAYERS_R1_PLUS_TOP16/`, `REFERENCE_REPLACEMENTS/`, `pli/` |

Every single file: [`COPIED_FILES.csv`](COPIED_FILES.csv).

**Not used, not copied:** `PL_EVALUATION_SAMPLE_V2`, `REFERENCE_PLAYERS_V2_STRONGER`, `LLM_PROMPT_REVISION/PRIVATE_RATING`, the superseded scoring list, `build_reference_sheets.py`, and older backups of the rating file.
