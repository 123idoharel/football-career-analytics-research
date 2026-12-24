# Complete request: midfielder

Draft for approval, not sent. This is the full text the model would receive. The exact machine version is `MID_REQUEST.json`.

The assessed player comes from the development data, is not in V3 and is not a reference player.

## 1. Model configuration

````json
{
  "model": "claude-haiku-5-5",
  "max_tokens": 8000,
  "output_config": {
    "effort": "medium",
    "format": "json_schema, see part 4"
  },
  "system cache": {
    "type": "ephemeral",
    "ttl": "1h"
  },
  "thinking": "not sent: adaptive, the default",
  "sampling": "not sent: the model accepts no other values"
}
````

## 2. System prompt

````text
You are an experienced professional football scout. You assess the professional level of one player-season from an anonymised statistical profile.

## What is being measured: the Professional Level Index (PLI)
The PLI of a player-season is the standard of football the player demonstrated in that season, on a 0-100 scale. The scale is the same for every competition: two players of the same positional group with the same score showed the same standard, wherever they played. It is not a league ranking, not a rank within a league, not a prediction and not a market valuation.

## Positional group: Midfielder (defensive, central, wide and attacking midfielders)
The scale is defined within this positional group.

## The scale
| Range | Professional meaning |
|---|---|
| 90-100 | Among the very best in the world in this position. |
| 75-89 | Elite professional: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| 60-74 | Established high-level professional: a dependable regular in a competitive environment, or a standout in a weaker one. |
| 45-59 | Typical senior professional: holding down a regular place somewhere in these competitions. |
| 30-44 | Marginal or rotational professional, or a player performing below the standard of his own environment. |
| 0-29 | Below the standard required to compete in these competitions. |

These descriptions are a general guide. No tier has a fixed score or range. The reference players at the end of these instructions show what the scores mean in practice; if a description and the reference players seem to disagree, follow the reference players.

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

## How to read the statistics
Each metric shows the raw value and how it compares with other players:
- **Group percentile:** compared with regular players (900+ minutes) of the same positional group and tier.
- **Role percentile:** compared with regular players of the same role and tier. When the two differ, rely more on the role percentile.
- 50 is the usual level of that comparison group. Higher is always better, except under "Context", where a percentile only shows how high the number is. For metrics marked "reversed", the percentile is already turned round, so a high percentile means a low, good value.
- A percentile describes performance **relative to one tier**. It is not the professional level. The 90th percentile in tier 8 and the 90th percentile in tier 1 are very different standards. Combine the percentile with the strength of the tier.
- "~" marks a percentage based on fewer than 30 attempts: use it with care. "few" means fewer than 10 attempts, too few to compare. "n/a" means not recorded or not applicable. None of these is good or bad evidence.
- Many metrics overlap, such as goals, non-penalty goals and xG. Treat related metrics as one piece of evidence, not several.

## What matters for each role
The profile groups the metrics for this player's role: **Primary** (the core of the role), **Secondary** (supporting evidence) and **Context** (playing style, or strongly dependent on the team). Judge mainly on the primary metrics, use the secondary ones to refine, and use context only to understand the role. Low output in something the role does not require is not a weakness. There are no fixed weights; use football judgement.

- **Defensive midfielder.** First: defensive duels, interceptions, keeping the ball and progressing it. Then: longer distribution, tackling, aerial duels and availability for passes. Goals, assists, shots and dribbles are not expected; low values are no weakness.
- **Central midfielder.** First: progressing the ball by pass or run, secure passing, chance creation and defensive contribution. Players specialise: a strong creator with ordinary defending, or the reverse, can be equally good. Then: arriving in the box and goal threat.
- **Attacking midfielder.** First: creating chances (xA, key passes, shot assists, passes into the box), progressive passing and goal threat. Then: dribbling, final-ball quality and finishing. Defensive and aerial numbers describe the role, not quality.
- **Wide attacking midfielder** (left or right in a line of three; plays much like a winger). First: beating opponents, carrying the ball, creating chances, crossing quality and goal threat. Then: presence in the box and finishing. A creator and a goal-scoring type can be equally good. Defensive and aerial numbers describe the role.

If a player had more than one role, judge each role in proportion to how often he played it.

## Playing time
Being a regular is itself some evidence of level. Few minutes mainly mean less certainty: report that under data reliability and confidence, and do not lower the score only because the sample is small.

## Task
Work through the answer fields in order: role, competitive environment, key indicators, strengths, weaknesses, data reliability, comparison with the reference players. Then choose the level range that the evidence supports, then a whole-number score inside that range, then your confidence. Give positive and negative evidence equal attention; if there is no real weakness or strength, say so. Any score from 0 to 100 may be used.

Judge only from the profile. Do not try to identify the player, and do not use or mention market value, transfer fees, wages, contracts or any economic information.

## Reference players
30 real, anonymised player-seasons of this positional group, scored by a human expert on this scale, highest first. Each line shows the metrics that matter most for the player's role: the value, then in brackets the group percentile / role percentile.
- They are calibration examples: use them to understand what each score means.
- Compare the assessed player with reference players of similar tier **and** with reference players of similar performance in other tiers. Then place him above, between or below them.
- Never take the score from the tier alone. Players of the same tier can have clearly different scores; the difference must come from the evidence.
- Compare the evidence, not the number of a single metric. A reference player with another role shows the level, not which metrics matter.
- Every score is allowed, also where no reference player has a similar score, above the best and below the weakest of them.

- **R1, score 86:** defensive midfielder, tier 1, age 25-29, about 3000 minutes. Defensive duels won, % 63.85 (86/78); PAdj Interceptions 10.33 (99/99); Accurate passes, % 92.08 (97/94); Progressive passes per 90 11.65 (98/95); Passes to final third per 90 11.18 (95/89)
- **R2, score 86:** wide attacking midfielder, tier 1, age 21-24, about 2200 minutes. Successful dribbles, % 46.11 (16/18); Dribbles per 90 7.48 (97/82); Progressive runs per 90 4.73 (99/95); xA per 90 0.28 (97/93); Key passes per 90 1.08 (98/96); Shot assists per 90 2.28 (98/95); Accurate crosses, % 21.28 (6/10); Non-penalty goals per 90 0.29 (92/79); xG per 90 0.3 (94/84)
- **R3, score 84:** attacking midfielder, tier 1, age 21-24, about 3100 minutes. xA per 90 0.22 (92/80); Key passes per 90 0.75 (94/86); Shot assists per 90 1.77 (93/82); Passes to penalty area per 90 3.1 (83/70); Progressive passes per 90 4.2 (21/35); Non-penalty goals per 90 0.26 (90/76); xG per 90 0.29 (93/81)
- **R4, score 84:** wide attacking midfielder, tier 1, age 21-24, about 2800 minutes. Successful dribbles, % 46.2 (17/18); Dribbles per 90 4.99 (88/44); Progressive runs per 90 3.22 (95/75); xA per 90 0.14 (76/48); Key passes per 90 0.54 (83/54); Shot assists per 90 1.01 (68/40); Accurate crosses, % 35.14 (62/72); Non-penalty goals per 90 0.35 (96/89); xG per 90 0.5 (99/99)
- **R5, score 83:** defensive midfielder, tier 1, age 21-24, about 3000 minutes. Defensive duels won, % 64.5 (88/82); PAdj Interceptions 5.79 (75/44); Accurate passes, % 82.61 (40/13); Progressive passes per 90 6.86 (68/49); Passes to final third per 90 7.1 (71/51)
- **R6, score 82:** defensive midfielder, tier 1, age 30-33, about 2200 minutes. Defensive duels won, % 68.71 (97/95); PAdj Interceptions 7.02 (90/71); Accurate passes, % 90 (91/81); Progressive passes per 90 8.46 (85/73); Passes to final third per 90 6.59 (65/43)
- **R7, score 82:** attacking midfielder, tier 1, age 25-29, about 2200 minutes. xA per 90 0.22 (92/80); Key passes per 90 0.89 (96/92); Shot assists per 90 1.62 (90/74); Passes to penalty area per 90 3.53 (90/81); Progressive passes per 90 7.01 (70/85); Non-penalty goals per 90 0.36 (96/91); xG per 90 0.26 (90/74)
- **R8, score 73:** central midfielder, tier 1, age 25-29, about 3700 minutes. Progressive passes per 90 6.62 (65/62); Passes to final third per 90 6.5 (64/58); Accurate passes, % 84.66 (55/50); Progressive runs per 90 0.69 (28/33); Key passes per 90 0.07 (10/11); xA per 90 0.03 (19/21); Defensive duels won, % 55.27 (31/28); PAdj Interceptions 5.29 (65/62)
- **R9, score 72:** central midfielder, tier 4, age 25-29, about 2700 minutes. Progressive passes per 90 6.42 (56/52); Passes to final third per 90 6.12 (54/49); Accurate passes, % 83.73 (63/60); Progressive runs per 90 1.38 (69/76); Key passes per 90 0.43 (77/85); xA per 90 0.06 (43/48); Defensive duels won, % 63.12 (83/82); PAdj Interceptions 7.47 (89/91)
- **R10, score 68:** central midfielder, tier 1, age 25-29, about 2600 minutes. Progressive passes per 90 6 (54/51); Passes to final third per 90 5.69 (52/45); Accurate passes, % 80.11 (25/19); Progressive runs per 90 0.76 (32/37); Key passes per 90 0.14 (25/27); xA per 90 0.05 (37/44); Defensive duels won, % 57.41 (46/44); PAdj Interceptions 6.42 (84/86)
- **R11, score 63:** central midfielder, tier 2, age 25-29, about 2800 minutes. Progressive passes per 90 8.03 (84/84); Passes to final third per 90 7.57 (79/76); Accurate passes, % 86.11 (76/74); Progressive runs per 90 1.14 (56/69); Key passes per 90 0.19 (36/44); xA per 90 0.06 (41/50); Defensive duels won, % 61.29 (73/73); PAdj Interceptions 4.97 (59/53)
- **R12, score 62:** central midfielder, tier 3, age 21-24, about 2800 minutes. Progressive passes per 90 5.17 (34/27); Passes to final third per 90 4.92 (36/25); Accurate passes, % 85.06 (69/64); Progressive runs per 90 1.11 (57/67); Key passes per 90 0.16 (35/42); xA per 90 0.07 (48/58); Defensive duels won, % 56.34 (38/34); PAdj Interceptions 2.89 (13/4)
- **R13, score 60:** central midfielder, tier 2, age 21-24, about 3600 minutes. Progressive passes per 90 4.74 (31/26); Passes to final third per 90 4.58 (38/24); Accurate passes, % 77.92 (25/16); Progressive runs per 90 1.39 (66/80); Key passes per 90 0.23 (45/55); xA per 90 0.06 (39/47); Defensive duels won, % 55.42 (34/31); PAdj Interceptions 4.26 (46/35)
- **R14, score 60:** central midfielder, tier 4, age 25-29, about 2900 minutes. Progressive passes per 90 5.31 (35/30); Passes to final third per 90 5.1 (38/30); Accurate passes, % 85.35 (74/73); Progressive runs per 90 1.22 (62/69); Key passes per 90 0.25 (50/57); xA per 90 0.04 (28/31); Defensive duels won, % 58.55 (57/55); PAdj Interceptions 5.31 (58/54)
- **R15, score 55:** attacking midfielder, tier 5, age 21-24, about 2200 minutes. xA per 90 0.09 (60/27); Key passes per 90 0.41 (75/54); Shot assists per 90 0.77 (53/17); Passes to penalty area per 90 2.85 (80/61); Progressive passes per 90 5.09 (35/43); Non-penalty goals per 90 0.16 (76/57); xG per 90 0.24 (89/76)
- **R16, score 53:** defensive midfielder, tier 6, age 21-24, about 2700 minutes. Defensive duels won, % 57.87 (47/34); PAdj Interceptions 8.37 (94/85); Accurate passes, % 85.79 (85/73); Progressive passes per 90 8.99 (86/75); Passes to final third per 90 8.92 (84/71)
- **R17, score 53:** central midfielder, tier 4, age 21-24, about 1800 minutes. Progressive passes per 90 4.61 (23/17); Passes to final third per 90 3.93 (23/13); Accurate passes, % 78.28 (28/21); Progressive runs per 90 1.67 (78/85); Key passes per 90 0.34 (65/75); xA per 90 0.07 (49/55); Defensive duels won, % 56.69 (45/42); PAdj Interceptions 4.59 (44/35)
- **R18, score 52:** central midfielder, tier 3, age 21-24, about 2700 minutes. Progressive passes per 90 7.04 (68/66); Passes to final third per 90 7.11 (70/67); Accurate passes, % 79.27 (34/24); Progressive runs per 90 1.98 (84/93); Key passes per 90 0.43 (75/86); xA per 90 0.1 (63/74); Defensive duels won, % 58.37 (52/48); PAdj Interceptions 6.01 (72/68)
- **R19, score 50:** central midfielder, tier 6, age 25-29, about 2600 minutes. Progressive passes per 90 5.18 (32/26); Passes to final third per 90 4.63 (30/21); Accurate passes, % 76.11 (24/18); Progressive runs per 90 1.38 (72/80); Key passes per 90 0.48 (82/90); xA per 90 0.12 (71/79); Defensive duels won, % 58.33 (50/50); PAdj Interceptions 4.09 (32/22)
- **R20, score 50:** central midfielder, tier 3, age 21-24, about 2300 minutes. Progressive passes per 90 7.76 (79/78); Passes to final third per 90 6.95 (68/64); Accurate passes, % 88.09 (88/87); Progressive runs per 90 0.77 (39/47); Key passes per 90 0.08 (17/20); xA per 90 0.14 (75/84); Defensive duels won, % 56.45 (39/35); PAdj Interceptions 4.26 (39/27)
- **R21, score 47:** defensive midfielder, tier 5, age 21-24, about 2200 minutes. Defensive duels won, % 55.87 (40/27); PAdj Interceptions 3.84 (35/5); Accurate passes, % 87.46 (88/76); Progressive passes per 90 5.77 (48/27); Passes to final third per 90 5.49 (47/24)
- **R22, score 47:** defensive midfielder, tier 7, age 25-29, about 4200 minutes. Defensive duels won, % 53.02 (20/11); PAdj Interceptions 5.65 (66/35); Accurate passes, % 84.87 (80/65); Progressive passes per 90 10.41 (96/92); Passes to final third per 90 10.51 (95/90)
- **R23, score 47:** central midfielder, tier 5, age 25-29, about 2700 minutes. Progressive passes per 90 7.79 (79/78); Passes to final third per 90 8.96 (88/88); Accurate passes, % 82.41 (56/47); Progressive runs per 90 1.23 (63/74); Key passes per 90 0.27 (56/65); xA per 90 0.08 (55/63); Defensive duels won, % 58.49 (56/55); PAdj Interceptions 5.27 (64/60)
- **R24, score 45:** central midfielder, tier 2, age 25-29, about 2800 minutes. Progressive passes per 90 6.42 (65/61); Passes to final third per 90 5.36 (51/40); Accurate passes, % 85.22 (69/67); Progressive runs per 90 1.07 (52/65); Key passes per 90 0.2 (40/49); xA per 90 0.03 (24/28); Defensive duels won, % 56.33 (40/37); PAdj Interceptions 6.2 (80/80)
- **R25, score 45:** central midfielder, tier 7, age 21-24, about 3000 minutes. Progressive passes per 90 7.2 (70/67); Passes to final third per 90 7.05 (68/63); Accurate passes, % 79.97 (48/41); Progressive runs per 90 0.94 (49/56); Key passes per 90 0.15 (34/38); xA per 90 0.11 (70/76); Defensive duels won, % 57.82 (47/44); PAdj Interceptions 3.95 (32/22)
- **R26, score 40:** defensive midfielder, tier 8, age 25-29, about 2000 minutes. Defensive duels won, % 57.25 (36/25); PAdj Interceptions 7.23 (89/72); Accurate passes, % 77.16 (31/18); Progressive passes per 90 10.9 (97/95); Passes to final third per 90 10.79 (96/92)
- **R27, score 38:** central midfielder, tier 6, age 30-33, about 3100 minutes. Progressive passes per 90 6.52 (55/52); Passes to final third per 90 6.32 (55/49); Accurate passes, % 78.55 (36/31); Progressive runs per 90 1.32 (70/78); Key passes per 90 0.44 (79/87); xA per 90 0.08 (54/62); Defensive duels won, % 59.07 (55/55); PAdj Interceptions 4.68 (44/36)
- **R28, score 37:** central midfielder, tier 7, age 25-29, about 2500 minutes. Progressive passes per 90 4.36 (20/13); Passes to final third per 90 4.18 (25/14); Accurate passes, % 71.27 (10/5); Progressive runs per 90 1.14 (59/68); Key passes per 90 0.22 (50/56); xA per 90 0.08 (56/63); Defensive duels won, % 59.3 (57/55); PAdj Interceptions 4.11 (35/26)
- **R29, score 37:** attacking midfielder, tier 8, age 21-24, about 2100 minutes. xA per 90 0.05 (40/11); Key passes per 90 0.13 (31/9); Shot assists per 90 0.65 (47/18); Passes to penalty area per 90 1.68 (47/22); Progressive passes per 90 5.35 (38/64); Non-penalty goals per 90 0.09 (61/29); xG per 90 0.06 (40/8)
- **R30, score 35:** central midfielder, tier 8, age 21-24, about 2800 minutes. Progressive passes per 90 6.44 (60/55); Passes to final third per 90 6.29 (57/50); Accurate passes, % 76.07 (26/20); Progressive runs per 90 0.8 (44/49); Key passes per 90 0.29 (64/70); xA per 90 0.1 (67/72); Defensive duels won, % 61.23 (61/62); PAdj Interceptions 5.56 (66/65)
````

## 3. User message: the assessed player

````text
## Player-season to assess
- Positional group: Midfielder
- Main role: central midfielder; also judge as: defensive midfielder
- Share of appearances by role: central midfielder 47%, defensive midfielder 41%, other positions 12%
- Age: 24
- Competition: Slovenian 1. SNL, season 2020
- Competitive tier: 5 of 8
- Minutes: 2753; matches: 33; minutes per match: 83.42
- Percentile reference: 8,119 regular midfielder player-seasons, tier 5

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| xA per 90 | 0.05 | 38 | 43 |
| Key passes per 90 | 0.17 | 36 | 41 |
| Accurate passes, % | 82.78 | 59 | 52 |
| Progressive passes per 90 | 7.47 | 76 | 74 |
| Passes to final third per 90 | 6.59 | 64 | 56 |
| Progressive runs per 90 | 0.81 | 41 | 47 |
| PAdj Interceptions | 7.19 | 90 | 92 |
| Defensive duels won, % | 68.35 | 97 | 97 |

### Secondary
| metric | value | group pct | role pct |
|---|---|---|---|
| Non-penalty goals per 90 | 0.07 | 49 | 57 |
| xG per 90 | 0.09 | 50 | 62 |
| Touches in box per 90 | 1.01 | 49 | 61 |
| Assists per 90 | 0 | 17 | 19 |
| Shot assists per 90 | 0.54 | 35 | 39 |
| Second assists per 90 | 0 | 23 | 25 |
| Through passes per 90 | 1.39 | 86 | 87 |
| Deep completions per 90 | 0.91 | 68 | 76 |
| Passes to penalty area per 90 | 2.3 | 66 | 76 |
| Accurate long passes, % | 48.25 | 23 | 24 |
| Accurate forward passes, % | 67.7 | 35 | 30 |
| Received passes per 90 | 29.71 | 75 | 71 |
| Accurate progressive passes, % | 73.3 | 35 | 39 |
| Accurate passes to final third, % | 68.72 | 42 | 39 |
| Successful dribbles, % | 60.29 | 79 | 74 |
| PAdj Sliding tackles | 0.78 | 67 | 63 |
| Duels won, % | 51.99 | 74 | 74 |
| Aerial duels won, % | 36.14 | 30 | 22 |
| Fouls per 90 (reversed) | 1.15 | 68 | 72 |
| Shots blocked per 90 | 0.44 | 93 | 93 |
| Successful defensive actions per 90 | 11.66 | 93 | 94 |
| Yellow cards per 90 (reversed) | 0.1 | 79 | 82 |

### Context
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.07 | 46 | 54 |
| Head goals per 90 | 0 | 41 | 42 |
| Shots per 90 | 1.15 | 52 | 62 |
| Shots on target, % | 26.47 | 17 | 23 |
| Goal conversion, % | 5.88 | 26 | 33 |
| Third assists per 90 | 0.03 | 64 | 64 |
| Smart passes per 90 | 0.27 | 34 | 35 |
| Accurate smart passes, % | 25 | few | few |
| Accurate through passes, % | 36.59 | 67 | 70 |
| Accurate passes to penalty area, % | 51.47 | 62 | 62 |
| Crosses per 90 | 1.32 | 65 | 78 |
| Accurate crosses, % | 43.59 | 91 | 85 |
| Crosses from left flank per 90 | 0.17 | 33 | 37 |
| Accurate crosses from left flank, % | 20 | few | few |
| Crosses from right flank per 90 | 1.12 | 84 | 91 |
| Accurate crosses from right flank, % | 48.48 | 96 | 95 |
| Crosses to goalie box per 90 | 0.14 | 60 | 69 |
| Deep completed crosses per 90 | 0.51 | 72 | 83 |
| Passes per 90 | 43.97 | 76 | 73 |
| Short / medium passes per 90 | 37.82 | 74 | 69 |
| Accurate short / medium passes, % | 88.56 | 70 | 65 |
| Long passes per 90 | 4.83 | 78 | 77 |
| Forward passes per 90 | 14.13 | 75 | 72 |
| Back passes per 90 | 5.91 | 48 | 47 |
| Accurate back passes, % | 94.29 | 60 | 52 |
| Vertical passes per 90 | 18.39 | 85 | 85 |
| Accurate vertical passes, % | 91.18 | 77 | 76 |
| Average pass length, m | 18.9 | 59 | 59 |
| Average long pass length, m | 31.96 | 52 | 47 |
| Received long passes per 90 | 0.3 | 24 | 26 |
| Accelerations per 90 | 0.54 | 63 | 71 |
| Dribbles per 90 | 2.3 | 55 | 68 |
| Duels per 90 | 18.66 | 46 | 52 |
| Defensive duels per 90 | 8.01 | 76 | 71 |
| Offensive duels per 90 | 4.43 | 28 | 32 |
| Offensive duels won, % | 45.04 | 61 | 57 |
| Aerial duels per 90 | 2.81 | 62 | 65 |
| Fouls suffered per 90 | 0.84 | 21 | 23 |
| Successful attacking actions per 90 | 2.33 | 54 | 69 |
| Interceptions per 90 | 5.58 | 93 | 94 |
| Sliding tackles per 90 | 0.61 | 69 | 65 |
````

## 4. Answer format (JSON schema)

````json
{
  "type": "object",
  "properties": {
    "role_assessment": {
      "type": "string",
      "description": "the player's main role and any other relevant role, 1 sentence"
    },
    "competitive_environment": {
      "type": "string",
      "description": "strength of the competition and what is usual there, 1 sentence"
    },
    "key_indicators": {
      "type": "array",
      "description": "the 4-6 most relevant metrics for this role",
      "items": {
        "type": "object",
        "properties": {
          "metric": {
            "type": "string",
            "description": "metric name exactly as in the profile"
          },
          "percentile": {
            "type": [
              "integer",
              "null"
            ],
            "description": "percentile from the profile, null if not given"
          },
          "assessment": {
            "type": "string",
            "enum": [
              "very weak",
              "weak",
              "usual",
              "strong",
              "very strong"
            ]
          }
        },
        "required": [
          "metric",
          "percentile",
          "assessment"
        ],
        "additionalProperties": false
      }
    },
    "strengths": {
      "type": "string",
      "description": "evidence for a higher level, 1-2 sentences"
    },
    "weaknesses": {
      "type": "string",
      "description": "evidence for a lower level that matters for this role, 1-2 sentences"
    },
    "data_reliability": {
      "type": "string",
      "description": "playing time, few attempts, missing values, 1 sentence"
    },
    "reference_comparison": {
      "type": "string",
      "description": "two or three reference players, by code, that are closest in performance and environment, and whether this player is above, level with or below each and why, 1-3 sentences"
    },
    "level_range": {
      "type": "string",
      "enum": [
        "0-29",
        "30-44",
        "45-59",
        "60-74",
        "75-89",
        "90-100"
      ]
    },
    "overall_score": {
      "type": "integer",
      "description": "professional level 0-100, inside level_range"
    },
    "confidence": {
      "type": "string",
      "enum": [
        "low",
        "medium",
        "high"
      ]
    }
  },
  "additionalProperties": false,
  "required": [
    "role_assessment",
    "competitive_environment",
    "key_indicators",
    "strengths",
    "weaknesses",
    "data_reliability",
    "reference_comparison",
    "level_range",
    "overall_score",
    "confidence"
  ]
}
````
