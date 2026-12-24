# Reference players: official set


Source of the scores: `PL_LLM_DEVELOPMENT_STEP/3.1/RATING_R1.xlsx`, read directly by `pli/llm_revised/anchors.py`. No score is typed anywhere else in the code.

## Numbers

| | GK | DEF | MID | FWD | Total |
|---|---|---|---|---|---|
| Valid reference players | 28 | 28 | 30 | 26 | 112 |
| Included in each request of that position | 28 | 28 | 30 | 26 | |
| Lowest-highest score | 32-84 | 33-88 | 35-86 | 35-86 | |
| Examples with 75 or more | 5 | 4 | 7 | 3 | 19 |
| Examples from 45 to 74 | 17 | 19 | 18 | 18 | 72 |
| Examples below 45 | 6 | 5 | 5 | 5 | 21 |
| Largest empty stretch | 48-53 | 73-83 | 73-82 | 67-84 | |

All eight tiers are covered in every position, with at least three players each.

**Unusable players: none.** All have a score, statistics and at least 1,800 minutes.

## All players of the position, not a subset

Every request contains all reference players of the assessed player's position.

- A subset chosen for each player would need a rule such as "same tier" or "similar statistics", and that rule would steer the score.
- All players of a position are scored against the same examples, so differences come from the player.
- The text is identical for the whole position, so it can be cached. Reading it costs 10% of the normal price.

## Fields

| Included | Left out, and why |
|---|---|
| Score, sub-position, tier | Name, club, player ID, reference code: identity |
| Age group, minutes rounded to 100 | Exact age and minutes: identify the player together with the league |
| Primary metrics of the sub-position: value, group and role percentile (goalkeepers: also secondary metrics, one percentile) | Competition and season: "La Liga 2024, age 17" would reveal the player |
| | Other metrics: they would make the text several times longer |
| | Market value, awards, classical and LLM scores: forbidden |

A very well-known player might still be recognised from the numbers, but nothing in the text names him.

## Overlap with V3

**None.** 17 earlier reference players were also in V3 (the 16 top players of 2024/25 and `FWD-R007`). On 2026-12-24 the researchers replaced them with 17 other tier 1 development players, chosen from 51 candidates and newly rated (codes `REP-01` to `REP-17`). All five V3 files were checked. V3 keeps every player and is scored completely.

## Independence from the classical index

- No classical score, weight or block was used in the ratings or in this code. Only the researcher can confirm this for his or her own judgement.
- The first 96 scores were rescaled on 2026-12-23 (median 52.5, the middle of the study's scale; the classical index uses the same midpoint). The order did not change. The 17 new scores were **not** rescaled, so the two parts were not put on the scale in exactly the same way.

## Weaknesses

1. **Tier still dominates.** Tier alone explains 74% of the score differences; adding the average percentile of the primary metrics gives 81%. Within one position and tier, the link between score and performance is 0.49 (0.31 for the first players alone).
2. **No example at 90 or more.** The highest are 88 (defenders), 86 (midfielders, forwards) and 84 (goalkeepers). The prompt allows higher scores, but the model never sees one.
3. **Empty stretches:** 67-84 for forwards, 73-83 for defenders, 73-82 for midfielders.
4. **No wing-back example;** only two wide attacking midfielders and four attacking midfielders.
5. **Rating:** the raters saw names. The two rating columns for the 17 replacements are identical in every row, so they count as one shared rating, and agreement between raters cannot be reported.
