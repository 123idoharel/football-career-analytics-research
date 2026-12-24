# How the percentiles are calculated (final draft)

Code: `pli/llm_revised/reference.py`.

## Reference groups

- **Players:** development players only, with 900 or more minutes. Evaluation and calibration players are never included.
- **Group percentile:** same positional group and tier.
- **Role percentile:** same sub-position (10 roles) and tier. Outfield only; goalkeepers have one role.
- **All seasons are used together.** There is no division into periods.

## Minimum size and fallbacks

At least **150 player-seasons** per metric. The largest sampling error of a percentile is then about 4 points. The smallest group has 550 player-seasons and the smallest role 323, so fallbacks are rare: 10 of 6,904 combinations.

| Percentile | If there are too few | If still too few |
|---|---|---|
| Group | (not needed) | `n/a` (only penalty conversion) |
| Role | same role, tier plus and minus one | `n/a` (only penalty conversion) |

## Calculation

- Percentile = share of the reference with a lower value; equal values count half. Rounded, from 1 to 99.
- **Direction:** conceded goals, fouls and yellow cards are reversed, so a high percentile is always good. They are marked "reversed".
- **Context metrics** (for example passes per 90 or shots faced) get a percentile that only shows how high the number is. The prompt says so.

## Missing values and few attempts

| Case | Shown | Reason |
|---|---|---|
| Not recorded, or no attempts | `n/a` | Neither good nor bad evidence |
| Percentage with fewer than 10 attempts | raw value and `few` | One success changes it by 10 points or more |
| Percentage with 10-29 attempts | `~` before the percentile | Standard error about 9-16 points |
| Percentage with 30 or more attempts | percentile | |

Percentages are compared only with players who have 30 or more attempts (10 or more if that leaves fewer than 150 players). Attempts are calculated from the volume metric and minutes.

A player below 900 minutes is compared with regular players. The prompt says few minutes should lower confidence, not the score itself.

`Back passes received as GK per 90` is hidden: it is 0 for 90% of regular goalkeepers and looks like missing data. The V3 dataset is not changed.

## Limits

- **Differences between years remain.** Some metrics changed level over time (for example "smart passes" fell clearly after 2018), so the same value counts equally in every season. To be reported as a limitation, with a check of average LLM scores by season.
- A percentile is relative to one tier. The prompt warns that the 90th percentile in tier 8 is not the 90th in tier 1.
- Competitions inside one tier differ.
