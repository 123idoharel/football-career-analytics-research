# Final LLM configuration for approval


2026-12-24. **Nothing was scored and no request was sent. V3 and the frozen LLM code are unchanged.**

## Where to look

| File | Content |
|---|---|
| **`FULL_REQUESTS/`** | **One complete request per position (GK, DEF, MID, FWD): `.md` to read, `.json` exactly as it would be sent** |
| `06_REFERENCE_PLAYERS.md` | Reference players: numbers, fields, overlap, weaknesses |
| `04_ROLE_PRIORITIES.md` | Approved metric priorities |
| `03_PERCENTILE_METHOD.md` | Percentiles |
| `01`, `02`, `05` | Texts and further examples |
| `SUPERSEDED_SCORING_LIST_WITHOUT_REFERENCE_PLAYERS.csv` | Not used any more: all of V3 is scored |
| `VALIDATION_ONLY_NO_REFERENCES/` | Versions without reference players, never for final scores |

Code: `pli/llm_revised/`; the experiment is run by `experiment.py`, which was rehearsed with simulated answers.

## Where each requested part is in the request

| Part | Place |
|---|---|
| Role definition | System prompt, first lines |
| Professional Level Index | "What is being measured" |
| 0-100 scale | "The scale" |
| Tier context | "Competitive environment" |
| Position and sub-position priorities | "What matters for each role"; metrics are sorted in the user message |
| Group and role percentiles | "How to read the statistics"; values in the user message |
| Reference players and scores | "Reference players", end of the system prompt |
| Assessed player | User message |
| Evidence before score | "Task", enforced by the field order of the schema |
| JSON schema | `output_config` |

## Model configuration

| Setting | Value |
|---|---|
| Model | `claude-haiku-5-5` |
| Effort | `medium` (the model's default); it decides itself how much to think |
| Sampling | Not sent; the model accepts no other values |
| Maximum answer | 8,000 tokens, including thinking |
| Calls | Five identical requests per player-season, averaged without rounding; at least four valid |
| Sending | Message Batches API (50% cheaper) |

## Tokens per request (estimates)

| | GK | DEF | MID | FWD |
|---|---|---|---|---|
| System prompt | 7,700 | 7,400 | 8,700 | 7,600 |
| of which reference players | 5,000 | 4,400 | 5,500 | 4,600 |
| Assessed player | 750 | 2,120 | 2,140 | 2,060 |
| Answer | 500-850, up to about 1,650 if the model thinks a lot | | | |

Calculated from the real token counts of earlier runs: within 0.3% for system prompts and 15% for single player messages.

## Caching

- The system prompt is identical for all players of a position and is stored for one hour. Reading it costs 10% of the normal price.
- Players are sent position by position, so the stored text stays in use.
- Anthropic does not guarantee this in batches and gives a usual range of 30-98%. In our earlier main runs almost all system prompt tokens were read from the cache.

## Calls, cost and time

| | Validation | Full V3 evaluation |
|---|---|---|
| Calls | 14,272 | 45,705 (9,141 x 5) |
| With caching | about $3-4 | about $12-16 |
| Without caching | about $6-7 | about $28-32 |
| Without caching, much thinking | about $9 | about $41 |
| Spending limit in the code | $15 | $45 |
| Time | about 1-3 hours | about 3-4 hours |

Batches of 2,000 are sent one after the other, so spending can be checked before each. That takes longer than sending everything at once. Anthropic's limit is 24 hours per batch.

## Validation before the full run

| Version | Content |
|---|---|
| P0 | Current prompt, no reference players |
| B | Revised prompt without reference players |
| **C** | **Final configuration, with reference players** |

I removed version A (without role priorities), because the priorities are already approved.

1. **Controlled pairs:** 160 profiles with six changed copies, three versions: 3,360 calls.
2. **Comparison:** 640 new players, three versions, two calls: 3,840 calls.
3. **Hidden reference players:** in four rounds, a quarter of the 112 is removed from the prompt and scored; three versions, two calls: 672 calls.
4. **Confirmation:** the chosen version against P0, 640 other players, five calls: 6,400 calls.

Total **14,272 calls**. No player from V3 and, except in step 3, no reference player takes part. The 1,440 players are drawn (`PL_LLM_VALIDATION_V3/VALIDATION_PLAYERS.csv`).

**Must pass:** at least 90% correct directions in step 1; agreement between calls at most 0.02 below P0; at least 98% valid answers and correct percentiles; middle players within 3 points across positions.

**Ranking criteria:** next-season moves to stronger or weaker tiers; ranking agreement with the hidden ratings within tier; correct directions. Average, spread, classical scores, market value and awards are never used to choose. If nothing beats P0, P0 stays.

**Tier check:** I report how much of the score tier alone explains. If C follows tier more and performance less than B, I bring that to you before anything is frozen.
