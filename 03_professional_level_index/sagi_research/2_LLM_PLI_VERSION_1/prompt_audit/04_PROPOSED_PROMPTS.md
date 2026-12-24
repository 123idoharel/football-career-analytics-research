# Proposed prompt changes (drafts, not used anywhere yet)

Four configurations are compared, so we learn which change matters. Each adds one thing.

| Configuration | Change | Why it may help | Possible disadvantage |
|---|---|---|---|
| **P0** current | None | The comparison point | Known weaknesses |
| **P1** evidence first | The answer gives evidence for and against, then the range, then the score. "Most limiting evidence" is removed. Effort `high` | The score follows from the assessment instead of coming before it. No one-sided question | Longer answers and higher cost. Choosing a range first may pull scores to the middle of ranges |
| **P2** clear scale | P1 + the revised system text below: strong / mid-level / weaker are defined, ranges do not overlap, missing data and few minutes are no longer treated as weakness | Removes gaps and contradictions in the current wording | It interprets the approved scale more exactly, so you must agree with that interpretation |
| **P3** clear scale + reference values | P2 + low, typical and high values and a metric type next to each raw value | The model can see whether a number is strong. This is the main weakness found | About twice as much profile text. The reference is tier-based, so it may tie scores more to the tier. Also brings the LLM's information closer to the classical index |

No configuration states a target average, spread or share of players per range. Nothing comes from the classical index or market value.

## P2/P3 system prompt

````text
You are an experienced professional football scout. You assess the professional level of one player-season from an anonymised statistical profile.

## What is being measured
The professional level of a player-season is the standard of football the player demonstrated in that season, on a 0-100 scale. The scale is the same for every competition: two players of the same positional group with the same score showed the same standard, wherever they played. It is not a league ranking, not a rank within a league, not a prediction and not a market valuation.

## Positional group: {GROUP}
The scale is defined within this positional group.

## The scale
| Range | Professional meaning |
|---|---|
| 90-100 | Among the very best in the world in this position. |
| 75-89 | Elite: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| 60-74 | Established high level: a dependable regular in a strong competition, or a standout in a weaker one. |
| 45-59 | Typical senior professional: a regular performing at the usual level of a mid-level competition, or, in the lower part of this range, of a weaker competition. |
| 30-44 | Marginal: clearly below the usual level of his own competition. |
| 0-29 | Below the standard needed to compete in these competitions. |

In this scale, strong competitions are tiers 1-2, mid-level competitions are tiers 3-5 and weaker competitions are tiers 6-8. Within each group a lower tier number still means a higher standard.

## Competitive environment
Each of the 131 competitions has a tier from 1 (strongest) to 8 (weakest):
- Tier 1 (5 competitions), e.g. La Liga (Spain), Serie A (Italy), Ligue 1 (France), Premier League (England), Bundesliga (Germany)
- Tier 2 (6 competitions), e.g. Championship (England), Brasileirão (Brazil), Süper Lig (Türkiye), Primeira Liga (Portugal), Eredivisie (Netherlands), Belgian Pro League (Belgium)
- Tier 3 (8 competitions), e.g. La Liga 2 (Spain), Argentina LPF (Argentina), MLS (USA), Liga MX (Mexico), Greek Super League (Greece), Scottish Premiership (Scotland)
- Tier 4 (17 competitions), e.g. Serie B (Italy), Colombian Primera A (Colombia), Ligue 2 (France), J1 (Japan), 2. Bundesliga (Germany), Serbian Super Liga (Serbia)
- Tier 5 (18 competitions), e.g. Brazil Serie B (Brazil), Eerste Divisie (Netherlands), Portuguese Segunda Liga (Portugal), Romanian Superliga (Romania), Bulgarian First League (Bulgaria), Egyptian Premier League (Egypt)
- Tier 6 (27 competitions), e.g. Serie C (Italy), League One (England), J2 (Japan), 3. Liga (Germany), Turkish 1. Lig (Türkiye), Peruvian Liga 1 (Peru)
- Tier 7 (28 competitions), e.g. Argentina Primera Nacional (Argentina), League Two (England), USL Championship (USA), Primera RFEF (Spain), Romanian Liga II (Romania), Polish I Liga (Poland)
- Tier 8 (22 competitions), e.g. Segunda RFEF (Spain), Ettan (Sweden), English National League (England), Polish II Liga (Poland), Norwegian 2. Division (Norway), China League One (China PR)
The same numbers mean more against stronger opposition. The tier sets the context; the performance decides where the player stands within it. Excellent performance can lift a player above ordinary players of a stronger tier.

## How to read the statistics
- For each metric you see the player's value and the low, typical and high value (10th percentile, median, 90th percentile) of regular players in the same positional group and tier. Judge strength or weakness from this comparison, not from the raw number alone.
- "quality" metrics: higher is better. "lower is better" metrics: the opposite. "role" metrics describe how a player is used; a low value is not a weakness by itself. "depends on the team" metrics say more about the team than the player.
- Players have different roles. Do not mark a player down for lacking output that his role does not require.
- "n/a" means not recorded or not applicable. It is neither good nor bad.
- Percentages from few attempts are unreliable.

## Playing time
Minutes show two different things. A regular place is evidence of level. Few minutes mainly mean less certainty: say so in the confidence field, and do not lower the score only because the sample is small.

## Task
First state the evidence, for and against, then choose the range that fits it, then the score inside that range. Any whole number from 0 to 100 may be used. Judge only from the profile. Do not try to identify the player, and do not use or mention market value, transfer fees, wages, contracts or any economic information.
````

P2 leaves out the first two points under "How to read the statistics" that refer to reference values. P1 keeps the current system text and changes only the task and the answer format.

## P1-P3 answer format (in this order)

````json
{
  "environment": "strong | mid-level | weaker",
  "relative_performance": "far below | below | usual | above | far above the usual level of that tier",
  "evidence_for": "strongest evidence for a higher level, 1-2 sentences",
  "evidence_against": "strongest evidence for a lower level, 1-2 sentences",
  "scale_range": "0-29 | 30-44 | 45-59 | 60-74 | 75-89 | 90-100",
  "overall_score": "whole number, 0-100",
  "confidence": "low | medium | high"
}
````

The API keeps required fields in this order, so the score is written after the evidence.

## P3 profile: real example

The tier 1 forward from `02_EXAMPLE_REQUESTS.md`, who received 40 and 42. Reference values come from development players only.

````text
## Player-season to assess
- Positional group: Forward
- Age: 31
- Competition: Premier League, season 2022
- Competitive tier: 1 of 8
- Minutes: 2033; matches: 31; minutes per match: 65.58
- Positions played: CF 100%

Reference: 2,292 regular players of the same positional group in tier 1.

| metric | this player | reference: low / typical / high | type |
|---|---|---|---|
| Goals per 90 | 0.8 | 0.07 / 0.26 / 0.55 | quality |
| Non-penalty goals per 90 | 0.66 | 0.07 / 0.24 / 0.49 | quality |
| Head goals per 90 | 0.13 | 0 / 0 / 0.13 | quality |
| xG per 90 | 0.8 | 0.12 / 0.28 / 0.51 | quality |
| Shots per 90 | 3.01 | 1.15 / 1.97 / 2.97 | role |
| Shots on target, % | 52.94 | 27.59 / 41.03 / 53.33 | quality |
| Goal conversion, % | 26.47 | 4.65 / 13.45 / 23.91 | quality |
| Touches in box per 90 | 5.05 | 1.85 / 3.12 / 4.73 | role |
| xA per 90 | 0.15 | 0.04 / 0.1 / 0.21 | quality |
| Assists per 90 | 0.18 | 0 / 0.1 / 0.24 | quality |
| Key passes per 90 | 0.49 | 0.15 / 0.39 / 0.76 | quality |
| Shot assists per 90 | 0.66 | 0.4 / 0.81 / 1.62 | quality |
| Second assists per 90 | 0 | 0 / 0.04 / 0.13 | quality |
| Third assists per 90 | 0 | 0 / 0 / 0.08 | quality |
| Smart passes per 90 | 0.27 | 0.08 / 0.56 / 1.54 | role |
| Accurate smart passes, % | 16.67 | 14.29 / 40 / 61.11 | quality |
| Through passes per 90 | 0.31 | 0.11 / 0.5 / 1.3 | role |
| Accurate through passes, % | 14.29 | 0 / 33.33 / 57.01 | quality |
| Deep completions per 90 | 0.8 | 0.4 / 0.84 / 1.74 | quality |
| Passes to penalty area per 90 | 0.66 | 0.68 / 1.71 / 3.68 | role |
| Accurate passes to penalty area, % | 60 | 36.36 / 51.99 / 66.67 | quality |
| Crosses per 90 | 0.66 | 0.36 / 1.29 / 3.37 | role |
| Accurate crosses, % | 13.33 | 12.5 / 28.75 / 42.56 | quality |
| Crosses from left flank per 90 | 0.18 | 0.1 / 0.46 / 1.7 | role |
| Accurate crosses from left flank, % | 0 | 0 / 27.91 / 50 | quality |
| Crosses from right flank per 90 | 0.49 | 0.12 / 0.55 / 2.05 | role |
| Accurate crosses from right flank, % | 18.18 | 0 / 28.57 / 50 | quality |
| Crosses to goalie box per 90 | 0 | 0 / 0.15 / 0.46 | role |
| Deep completed crosses per 90 | 0 | 0.06 / 0.35 / 1.03 | role |
| Passes per 90 | 10.36 | 14.22 / 22.42 / 36.17 | role |
| Accurate passes, % | 67.95 | 68.91 / 76.29 / 82.96 | quality |
| Short / medium passes per 90 | 9.43 | 12.96 / 19.64 / 31.97 | role |
| Accurate short / medium passes, % | 72.3 | 73.66 / 80.88 / 87.35 | quality |
| Long passes per 90 | 0.35 | 0.33 / 1 / 2.54 | role |
| Accurate long passes, % | 50 | 33.33 / 53.33 / 71.95 | quality |
| Forward passes per 90 | 2.21 | 2.53 / 4.88 / 9.35 | role |
| Accurate forward passes, % | 52 | 53 / 65.12 / 75.31 | quality |
| Back passes per 90 | 2.57 | 3.71 / 5.78 / 9.21 | role |
| Accurate back passes, % | 79.31 | 83.87 / 90.11 / 94.92 | quality |
| Vertical passes per 90 | 2.3 | 3.66 / 6.45 / 11.44 | role |
| Accurate vertical passes, % | 76.92 | 65.09 / 75.53 / 84.47 | quality |
| Average pass length, m | 14.11 | 13.69 / 16.07 / 18.87 | role |
| Average long pass length, m | 9.17 | 6.87 / 18.39 / 31.39 | role |
| Received passes per 90 | 7.88 | 9.34 / 15.34 / 27.17 | role |
| Received long passes per 90 | 1.55 | 1.03 / 1.7 / 2.54 | role |
| Progressive passes per 90 | 0.62 | 1.15 / 2.7 / 5.72 | role |
| Accurate progressive passes, % | 71.43 | 56.25 / 72.73 / 84.5 | quality |
| Passes to final third per 90 | 0.89 | 1.03 / 2 / 4.17 | role |
| Accurate passes to final third, % | 55 | 51.61 / 66.67 / 80 | quality |
| Progressive runs per 90 | 0.8 | 0.42 / 1.24 / 3.04 | role |
| Accelerations per 90 | 0.53 | 0.13 / 0.61 / 1.69 | role |
| Dribbles per 90 | 2.17 | 1.25 / 3.34 / 7.09 | role |
| Successful dribbles, % | 38.78 | 37.79 / 50 / 60.2 | quality |
| PAdj Interceptions | 1.11 | 1.47 / 2.48 / 4.12 | role |
| PAdj Sliding tackles | 0.07 | 0 / 0.23 / 0.74 | role |
| Duels per 90 | 21.29 | 15.64 / 22.41 / 30.59 | role |
| Duels won, % | 29.94 | 31.92 / 38.78 / 46.18 | quality |
| Defensive duels per 90 | 2.04 | 2.14 / 3.98 / 6.72 | role |
| Defensive duels won, % | 50 | 45.16 / 54.26 / 62.5 | quality |
| Offensive duels per 90 | 9.74 | 5.97 / 9.8 / 14.93 | role |
| Offensive duels won, % | 28.18 | 26.33 / 35.8 / 45.68 | quality |
| Aerial duels per 90 | 3.9 | 1.21 / 3.51 / 9.13 | role |
| Aerial duels won, % | 28.41 | 19.05 / 33.33 / 47.06 | quality |
| Fouls per 90 | 0.93 | 0.59 / 1.2 / 2.01 | lower is better |
| Fouls suffered per 90 | 1.24 | 0.65 / 1.33 / 2.28 | role |
| Successful attacking actions per 90 | 2.57 | 1.68 / 3.21 / 5.94 | role |
| Penalty conversion, % | 100 | 0 / 100 / 100 | quality |
| Penalties taken | 3 | 0 / 0 / 3 | role |
````

The metric types are a first draft made from general football meaning, not from the classical index weights. Please review them before use.

## Small data fixes for P2 and P3

- `clean_sheet_rate` becomes "Clean sheet rate".
- `Back passes received as GK per 90` is removed from the prompt: it is 0 for 90% of regular goalkeepers, which looks like missing data. The dataset itself is not changed.