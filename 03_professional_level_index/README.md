# Professional level index

A cross-league measure of a player's **current demonstrated professional level**, designed
to be independent of market valuation. Led by Sagi.

> **Built, in two independent ways, and compared.** The classical statistical index is final
> and frozen; the first LLM-scored index is final and frozen; a revised LLM version is in
> progress. Scores exist and are stored here. The comparison between the two approaches is
> itself one of the results.
>
> **Part 3 is unfinished.** Its prompt validation was still running when the work was handed
> over, so there are no version 2 scores. Do not read part 3 as a result.

## Contents

| | |
|---|---|
| [`methodology/`](methodology/) | the approved methodology, data-construction specification, handover notes, and the research guide archive |
| [`reference/`](reference/) | leagues, season windows, identity exceptions, metric sets, metric redundancy |
| [`awards/`](awards/) | award and honour records — Ballon d'Or, European Golden Shoe, FIFPro World 11 — with per-record provenance, completeness matrix and absence evidence |
| [`sagi_research/`](sagi_research/) | **Sagi's research — imported 2026-12-24.** The classical index, the LLM index, their comparison, and the revised LLM version in progress. 265 files, 141.0 MB. Start at its [`README.md`](sagi_research/README.md) |

## The two indices

Both score a player-season 0-100 on one scale across all 131 leagues, seasons 2015-2025.
Neither is given a classical score, a market value, an award or a player name when it scores.

| | population | method | status |
|---|---|---|---|
| [`1_CLASSICAL_PLI`](sagi_research/1_CLASSICAL_PLI/README.md) | 427,558 player-seasons, 111,935 players | indicators -> within league-season-position standardisation -> ability blocks -> reliability shrinkage -> league-strength context -> weighting -> 0-100 mapping | **final**, frozen 2026-12-23 |
| [`2_LLM_PLI_VERSION_1`](sagi_research/2_LLM_PLI_VERSION_1/README.md) | 5,634 player-seasons | Claude Haiku 5.5 reads raw metrics only, two calls averaged | **final**, frozen 2026-12-23 |
| [`3_LLM_PLI_VERSION_2`](sagi_research/3_LLM_PLI_VERSION_2/README.md) | 9,141 player-seasons planned | revised prompt, percentiles, 112 reference players, five calls | **in progress**, no scores yet |

### What the comparison showed

On the same player-seasons, the two indices correlate **0.47** (0.53 excluding goalkeepers).
The classical index tracks raw performance within position and tier more closely (0.60 against
0.42) and market value more closely (0.56 against 0.41). The LLM scored low and narrow — mean
40.1, SD 5.3, against the classical 47.6, SD 12.4 — using little of the scale it was given.

A prompt audit attributed that to three causes: the model saw raw numbers with no sense of what
is normal, it emitted the score before its reasoning, and it did not follow the scale as
written. Version 2 is the response to all three. **Version 1 and version 2 scores are not
comparable** — prompt, sample and call count all change.

Two limits are recorded by the work itself: goalkeeper scores are imprecise (median 90%
interval 46 points), so they are reported separately; and the comparison was not blind, because
the first evaluation had been seen before both indices were re-frozen.

## `reference/` is a live dependency, not just handover material

Stage 1 of the full research reads `leagues.csv`, `season_windows.csv` and
`identity_exceptions.csv` from this directory. They are inputs to
[`../02_feature_engineering/F1_population_and_targets/`](../02_feature_engineering/F1_population_and_targets/),
not only background for the index. Changing them changes the full research's population.

## Why the index is needed

The first paper found that **market value and transfers was the most important feature
family in every model**, while market value also enters the *definition* of the career
classes it was predicting. Its prominence therefore cannot be read as an independent
contribution — the confound is recorded by the study itself.

Separately, the full research found that the market-value objective retains well under half
of professional football metrics but a far higher share of contextual ones, while a genuine
football-performance objective reverses that ordering. Market valuation and demonstrated
professional performance are measuring different things.

The motivating argument, with its evidence and its limits, is set out in
[`../04_supplementary/PROFESSIONAL_LEVEL_INDEX_MOTIVATION.md`](../04_supplementary/PROFESSIONAL_LEVEL_INDEX_MOTIVATION.md).

## Known constraint

League coverage is strongly asymmetric — close to complete in the top tier and far sparser
in the lowest tiers in scope. Any cross-league measure built from this reference material
inherits that asymmetry, and it must be reported rather than smoothed over.
