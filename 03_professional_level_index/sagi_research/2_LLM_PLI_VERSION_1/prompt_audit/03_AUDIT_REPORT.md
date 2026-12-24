# LLM assessment audit

2026-12-24. **No scoring and no API call was made.** The findings use saved responses for development players: 1,200 player-seasons with two calls each, plus the 400-player pilot. No player here is used to tune on the new evaluation sample, and no classical score was used.

Files: `01_CURRENT_PROMPT.md` (exact prompt), `02_EXAMPLE_REQUESTS.md` (eight real requests with answers), `04_PROPOSED_PROMPTS.md` (drafts).

## 1. Main conclusion

The prompt and input do contribute to the low, narrow scores. The three strongest causes:

1. **The model sees raw numbers without knowing what is normal.** A tier 1 forward with 0.80 goals per 90 minutes scored 40 and 42. The answer called this "a modest return for a top-flight striker". In development data the 90th percentile for tier 1 forwards is 0.55.
2. **The score is written before the reasoning.** The answer format asks for the score first, so the explanation justifies a number already given.
3. **The scale is not followed.** The prompt says a typical performer should not fall below 45. Among regulars with middle output, 27% (tiers 1-2), 50% (tiers 3-5) and 85% (tiers 6-8) did.

The model itself also matters: Sonnet 5.5, with the same prompt and players, scored higher and separated players better (section 5).

**The gap to the classical index is not proof of error.** The classical 0-100 scale was fixed by hand-set points: 52.5 for the median regular and 67.5 for the median tier 1 regular. Its average of 47.6 and spread of 12.4 follow largely from those choices. The LLM never saw them. The evidence above does not depend on the classical index.

## 2. The current process, step by step

1. **Data.** One row per player-season: age, competition, season, tier, minutes, matches, up to three positions with shares, and the approved metrics of the positional group (21 for goalkeepers, about 65 for the others).
2. **Hidden from the model.** Name, club, nationality, height, foot, market value, awards and every classical result. A check stops any request containing the player's name, club or forbidden columns.
3. **Metric form.** Raw values only: per 90 minutes, percentages, a few in metres. No percentiles, averages or standardised values. Rounded to two decimals; 100 or more to whole numbers; missing values as `n/a`.
4. **Strong or weak?** The model gets no help. It must rely on its own football knowledge. Direction (for example, conceded goals: lower is better) is not stated.
5. **League difficulty.** Tier number (1-8), competition name, and up to six example competitions per tier.
6. **Style or ability?** The prompt gives no instruction on this. Volume metrics such as crosses or passes per 90 appear beside quality metrics without distinction.
7. **Playing time.** Minutes, matches and minutes per match are shown. The prompt says limited minutes "move a player down".
8. **Call.** Claude Haiku 5.5 through the Batch API, effort `medium`, up to 3,000 output tokens, default sampling (the model accepts no other temperature). Thinking is on by default, but the model decides whether to use it. Answer length suggests it rarely did: about 4% of answers used clearly more tokens than their text needs. This is an estimate, because thinking was not logged.
9. **Answer.** Fixed JSON: whole-number score, confidence, 2-4 sentences of reasoning, and the evidence that "most constrained the score".
10. **Failures.** Failed or unreadable answers, including refusals, are sent once more. All 11,268 evaluation calls were valid.
11. **Final score.** The mean of the calls (two so far), without further rounding or rescaling.

**Planned five calls.** The same request is sent five times, each without knowledge of the others, and averaged. They are independent repeats of one model, not five different judges: averaging removes random variation, **not** a shared bias. Rules still missing, which I recommend fixing beforehand: at least 4 of 5 valid answers required; no rounding of the mean; the spread of the five saved for each player.

## 3. Your questions, tested

| Question | Finding | Evidence (development players) |
|---|---|---|
| Are the ranges restrictive or ambiguous? | **Yes, ambiguous** | "Strong", "mid-level" and "weaker" are never linked to tiers. A typical regular in a weak league is not described. Ranges overlap at their edges (75 fits two) |
| Is average treated as poor? | **Yes** | See conclusion 3. In 215 answers that place the player at the lower end of the *typical* range (45-60), 98% of the scores are below 45 |
| Too cautious when uncertain? | **Partly** | Players with typical output average 38.5 below 900 minutes and 45.2 above 2,700. The prompt asks for this. Confidence is "medium" in 96% of answers, so it carries almost no information |
| Too dependent on tier? | **Yes, relative to performance** | Tier alone explains 23% of score differences; output adds only 3%. With percentiles shown: 12% and 14% |
| Strong players in weak leagues penalised? | **Yes** | Top-fifth regulars in tiers 6-8 average 40.8, against 39.4 for middle ones. None reached 60, although the prompt allows 60-75 |
| Strong players in strong leagues high enough? | **No** | Top-fifth regulars in tiers 1-2 average 50.0, against 48.7 for middle ones. Highest: 60. The prompt's own wording suggests 75-90 for leading performers |
| Missing statistical context? | **Yes, the main weakness** | Middle-output forwards average 36.7, against 42-45 in other positions. With percentiles shown, forwards rise to 43.2 and the gap nearly closes |
| Can it separate average, good, excellent, world-class? | **Barely** | 74% of players fall in 30-45 and under 1% reach 60. Five values (33, 38, 40, 42, 50) make up 75% of all scores |

"Output" is the average within-league percentile of the five main metrics of the position. It is a simple check, not a full measure of level, and it does not come from the classical index.

## 4. Weaknesses in the wording

- **It pushes downwards.** It asks only for evidence that *limited* the score. It says weak metrics and few minutes move a player "down". 90+ is "reserved".
- **It mixes two ideas.** The scale should not depend on the competition, yet several ranges are defined by "his own environment".
- **`n/a` is not explained.** 43% of profiles have at least one.
- **One goalkeeper metric looks broken.** `Back passes received as GK per 90` is 0 for 90% of regular goalkeepers.

## 5. What earlier tests already show

| Setup (same prompt text) | Players | Mean | Spread (SD) | Link with output, same position and tier |
|---|---|---|---|---|
| Haiku, raw values (current) | 1,200 | 41.0 | 6.1 | 0.39 |
| Haiku, with within-league percentiles | 1,200 | 44.5 | 7.2 | 0.52 |
| Haiku, with 24 rated example players | 1,200 | 42.5 | 7.6 | 0.40 |
| Haiku, raw values (pilot) | 300 | 41.6 | 6.7 | 0.39 |
| Sonnet 5.5, raw values (same pilot players) | 300 | 47.5 | 9.0 | 0.65 |

- **Percentiles were tested and rejected**, because of the rule that players with similar statistics should get similar scores. That rule automatically punishes any setup that uses more of the scale, so I recommend not using it again.
- **The gain from percentiles is partly automatic:** the check uses the same percentiles the model was shown.
- **More context is not automatically more valid.** On one outside check, whether a player moves to a stronger tier next season, the setups were similar: 0.15 without percentiles and 0.14 with them (830 players). The validation must therefore use outside outcomes too.

## 6. Recommended validation

**Players.** Only development players never used before: about 65,400 are available, after excluding earlier development samples and everyone in the new evaluation sample. The new evaluation sample stays untouched.

**Step 1. Controlled pairs** (160 profiles). Change one thing and check the direction:

- better quality metrics: the score should rise
- same profile in a stronger tier: the score should rise
- only role metrics changed: the score should barely move
- fewer minutes: confidence should fall more than the score
- some values changed to `n/a`: the score should barely move

**Step 2. Compare P0-P3** on 640 new players (20 per position and tier), two calls each.

**Step 3. Confirm** the winner against P0 on another 640 players, five calls each. No prompt changes after this step.

**Criteria, fixed before any call**

| Criterion | Type |
|---|---|
| Correct direction in at least 90% of controlled pairs | Must pass |
| Agreement between repeated calls at most 0.02 below P0 | Must pass |
| Middle-output players within 3 points across positions | Must pass |
| Predicts moving to a stronger or weaker tier next season, within position and tier | Ranked |
| Agreement in ranking with your own ratings of the 96 reference players, within tier | Ranked |
| Share of correct directions in the controlled pairs | Ranked |

The passing configuration with the best average rank wins. Ties go to the simpler one. If none beats P0, P0 stays.

**Reported but never used to choose:** average, spread and share per range. **Not looked at until the prompt is frozen:** classical scores, market value, awards.

**Limits.** Your 96 ratings come from one person who saw the names. A move to a stronger league also depends on age, contracts and luck.

## 7. Cost and time (estimates)

| Item | Calls | Cost |
|---|---|---|
| Validation, all steps | about 16,000 | about $3-6 |
| Full evaluation, current prompt | 45,705 | $6.42-10.79 |
| Full evaluation, P3 with high effort | 45,705 | about $10-20 |

The proposed prompts are longer and may trigger more thinking, so their real cost is known only after step 2. Validation should take one to two hours of batch time, possibly longer.

## 8. Effects on the study

- Changing the prompt creates a **new version of the LLM index**. Report it as revised after the first evaluation. First-study LLM scores are not comparable with new ones.
- The new evaluation sample remains a fair test for players the LLM never scored. The 95 first-study players are already flagged.
- Reference values (P3) come from the same statistics as the classical index, so agreement between the two may rise simply because they share information. This must be reported as a limitation.
