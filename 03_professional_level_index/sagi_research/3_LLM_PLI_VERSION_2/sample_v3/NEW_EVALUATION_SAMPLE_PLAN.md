# New evaluation sample for the PLI comparison (version 2)

> **Update 2026-12-24:** Option D approved with 5 LLM calls per player-season. The separate 500 × 10 repeat test is dropped, so its cost no longer applies. The datasets are built: see `PL_EVALUATION_SAMPLE_V2/SAMPLING_REPORT.md` for the exact numbers, which replace the estimates below. Scoring is not approved yet.

**Recommendation: Option D, rounded to 8,000 player-seasons, with 5 LLM calls each.** About 4,600 players, 1,130 of them with four seasons, plus 280 Ballon d'Or player-seasons and a 500-observation repeat test with 10 calls. Likely cost about $7, at most about $11 without caching. No sample has been drawn and no paid call made.

## Decisions I need from you
1. **Main sample:** D at 8,000 player-seasons (my choice), or E at 10,000.
2. **LLM calls per player-season:** 5 (my choice) or 2, as in the first study. This must be fixed before any new score is seen.
3. **Calibration-group goalkeepers:** allow about 370, used only where untouched goalkeepers run out (tiers 1–3, and tier-5 four-season goalkeepers).
4. **2016–2021 Ballon d'Or editions:** also score the second half-season they cover (86 more player-seasons, about $0.06), or not.

## 1. Players and player-seasons are different counts
- A **player** appears once in the main sample. A **player-season** is one thing to score.
- A four-season player counts as 1 player but 4 player-seasons.
- **Available:** 18,038 evaluation-group players the LLM has never scored.
- **The limit is tier 1,** not money. Untouched players there: 233 defenders, 155 midfielders, 134 forwards and 24 goalkeepers (93 with the calibration group).

## 2. Main sample options (trial draws, not saved)
Costs are per pass, with caching / without. Margins are approximate 95% margins for overall agreement, unweighted / weighted.

**C. Balanced reference (previous recommendation)**
- 2,560 players, 640 four-season, 1,920 history seasons, **4,480 player-seasons**
- Exactly 640 per position, 320 per tier, 80 per cell
- $0.62 / $1.05 per pass; margin ±0.03 / 0.04

**D. Recommended**
- About 4,600 players, 1,130 four-season, 3,400 history seasons, **8,000 player-seasons**
- Goalkeepers 1,057, defenders 1,200, midfielders 1,176, forwards 1,165 (23–26% each)
- Tiers 1–8: 471, 571, 600, 556, 600, 600, 600, 600
- Cells: 150, except tier-1 forwards 115 and midfielders 126, and goalkeepers in tiers 1–4 at 80, 121, 150, 106
- $1.12 / $1.89 per pass; margin ±0.024 / 0.030
- Close to equal, and precise enough by position, tier and age. 19 leagues reach 60 players

**E. Large**
- About 5,860 players, 1,380 four-season, 4,140 history seasons, **10,000 player-seasons**
- Goalkeepers 1,249, defenders 1,600, midfielders 1,496, forwards 1,515 (21–27%)
- Tiers 1–8: 487, 700, 767, 706, 800, 800, 800, 800
- $1.41 / $2.36 per pass; margin ±0.021 / 0.026
- Better for leagues (about 25 reach 60), but only 16 more tier-1 players than D

**F. Very large**
- About 7,040 players, 2,030 four-season, 6,100 history seasons, **13,100 player-seasons**
- Goalkeepers 1,387, defenders 1,950, midfielders 1,846, forwards 1,856 (20–28%); tier 1 has 485, tier 8 has 1,000
- $1.87 / $3.12 per pass; margin ±0.019 / 0.023
- Mostly adds lower-tier players

**G. Above 10,000 players**
- Trial draw: 11,200 players, 2,160 four-season, 6,480 history seasons, **17,700 player-seasons**
- Goalkeepers only 1,447 (13%); tier 1 has 324, tier 7 has 1,813
- $2.55 / $4.24 per pass; margin ±0.015 / 0.018
- **Not recommended:** it breaks the balance you asked for and uses up almost every untouched player in scarce groups

**Why D and not larger:** E improves the margin by only about 0.003–0.004, and tier 1 hardly grows. D stays closer to equal and leaves more untouched players for a future check. Filling larger samples with development players is ruled out, because the classical index was built on them.

## 3. How players are chosen (unchanged)
- **Eligible:** 131 competitions, 2015–2025, at least 450 minutes, clear position, valid age, usable input metrics.
- **Drawn without replacement,** one main season per player, from 32 position × tier cells with a fixed seed.
- **Age bands:** ≤21, 22–25, 26–29, 30+; goalkeepers ≤23, 24–27, 28–31, 32+. Target is equal quarters.
- **Seasons:** proportional to population, with early seasons raised to about 7%. No league above 25% of its tier.
- **Four-season players:** *t* (2018 or later) and the three seasons before it, consecutive, same position group. League and tier changes are allowed and recorded. History seasons never enter cross-sectional results.
- **Missing season or under 450 minutes:** can be in the main sample, not in the four-season group.
- **Market value:** never used for selection; only checked after the draw. Expected in D: about 630 high (>€1.5M), 1,560 middle, 1,390 low (≤€250K), 1,010 missing.
- **Weights:** population ÷ sample by position, tier, age and four-season eligibility, adjusted to season totals. Small groups are merged.
- **Expected ages in D:** 970 / 1,280 / 1,200 / 1,150. **Seasons 2015–2025:** 314, 315, 351, 370, 401, 429, 481, 490, 484, 481, 482.

## 4. How many LLM calls per player-season?
**Measured** in the first study: one call has reliability (ICC) 0.85 overall, but only 0.76 among players of the same position and tier. Two calls on the same player differ by more than 5 points 8.7% of the time, and by more than 10 points 1.7%.

**Expected** effect of averaging (calculated from those values):
- **2 calls:** reliability 0.92 overall, 0.86 within a cell; typical error 1.8 points
- **3 calls:** 0.95 and 0.90; 1.4 points
- **5 calls:** 0.97 and 0.94; 1.1 points
- **10 calls:** 0.98 and 0.97; 0.8 points

So going from 2 to 5 is a real gain, mainly for comparing similar players. Going from 5 to 10 adds little. More calls reduce noise, but do **not** make the scores more correct.

**Extra calls and cost beyond the 2 normal calls** (with / without caching). Two calls add nothing: they are the baseline.
- **250 player-seasons:** 3 calls: +250, $0.04 / $0.06. 5 calls: +750, $0.11 / $0.18. 10 calls: +2,000, $0.28 / $0.47
- **500:** 3 calls: +500, $0.07 / $0.12. 5 calls: +1,500, $0.21 / $0.35. 10 calls: +4,000, $0.56 / $0.94
- **1,000:** 3 calls: +1,000, $0.14 / $0.24. 5 calls: +3,000, $0.42 / $0.71. 10 calls: +8,000, $1.12 / $1.89
- **All 8,000 (D):** 3 calls: +8,000, $1.12 / $1.89. 5 calls: +24,000, $3.36 / $5.66. 10 calls: +64,000, $8.96 / $15.08
- **All 10,000 (E):** 3 calls: +10,000, $1.41 / $2.36. 5 calls: +30,000, $4.22 / $7.09. 10 calls: +80,000, $11.26 / $18.92

**Extra time:** almost none up to 4,000 extra calls, because batches run side by side. For 24,000 extra calls, likely 5–30 minutes, or about 50 if batches ran one after another. For 64,000, up to about 2.3 hours one after another.

**Precision of the measured reliability** (simulated 95% margin on ICC, 5 calls): ±0.06 with 250, ±0.05 with 500, ±0.03 with 1,000, about ±0.01 with the full sample.

**Recommended design**
- **5 calls on every player-season.** The main LLM score is their average. Also report the first two calls alone, so results can be compared with the first study.
- **5 more calls on 500 main-sample players** (10 in total), balanced by position and tier and spread over ages and seasons. This tests directly whether one five-call average matches another.
- **Cheapest good alternative:** 2 calls on everything and 5 on 1,000.
- **Independent calls:** same frozen prompt, model and settings, no shared conversation, split over two days.

**Measures:** ICC for one call and for the average; Spearman between calls; mean absolute deviation; standard deviation per player-season; share of player-seasons ranging over 3, 5 and 10 points; share changing verbal band. Report overall and by position, tier, age and season.

## 5. Ballon d'Or sample (kept separate)
- **What our file has:** 323 nominations, editions 2015–2026. The 2020 award was cancelled.
- **Usable: 280 nominations,** all different player-seasons, 135 players: 135 forwards, 83 midfielders, 42 defenders, 20 goalkeepers.
- **Not usable in the main check:** the whole 2015 edition (23; it needs season 2014), 15 nominations of players missing from our data (such as Hazard, Bale, Agüero, Buffon), and 5 whose season is missing (Kroos twice, Bonucci twice, Varane once).
- **The 2026 ranking is out of date in our file.** It lists nominees only, but the results have been published. I would add the full ranking from the official site and check every row.
- **Season matching, 2022 onward:** the award covers August–July, which matches our split-year seasons.
- **Season matching, 2016–2021:** the award covered a calendar year, so it spans two of our seasons. Main match: the season that ended that year. The other half is decision 4; with it, 366 player-seasons.
- **2015 edition:** only its second half is in our data (16 nominees). Report separately, if at all.
- **Calendar-year leagues** match only partly (Messi in MLS, 2026 edition). Flag these.
- **Independence:** 172 of the 280 belong to development players the classical index learned from. Report the other 108 separately.
- **No double scoring:** a nominee who is also in the main sample is scored once and used in both. Main-sample selection ignores awards.
- **Hidden from both models:** name, nomination, rank and anything about awards. The existing prompt check already blocks identity.
- **Recognition risk:** famous players may be recognised from their numbers, so ask the name question for all of them.
- **What we test:** share in the top 1%, 5% and 10% of their position; nominees against other tier-1 players of the same position; and score against final rank.
- **Limits:** the award favours forwards and trophies, and counts the Champions League and international matches, which our data does not. This checks the very top only, not overall accuracy.
- **Cost, 280 player-seasons:** 2 calls $0.08 / $0.14; 5 calls (1,400 calls) $0.20 / $0.34. Adds a few minutes at most.

## 6. Total for the recommended design
- Main sample: 8,000 × 5 = 40,000 calls, $5.60 / $9.43
- Repeat test: 500 × 5 more = 2,500 calls, $0.35 / $0.59
- Ballon d'Or: 280 × 5 = 1,400 calls, $0.20 / $0.34
- Name question, once each: 8,280 calls, about $0.86
- **Total: about 52,200 calls, $7.01 with caching, $11.22 without**
- **Time:** likely 15–45 minutes of processing, about 2 hours if batches ran one after another. The Batch API allows up to 24 hours. Splitting the calls over two days adds waiting.

## 7. What is measured and what is estimated
- **Measured:** tokens and cost per call (11,268 calls, $1.58); caching worked on 99.97%; 4,000-call batches took 5–9 minutes; 11,268 calls in three parallel batches took about 9 minutes; reliability of single calls; Ballon d'Or counts.
- **Estimated:** all new costs and times, sample make-up (trial draws), margins, and reliability with 3, 5 or 10 calls. Runs above 11,268 calls have not been tried; our account's batch limit must be checked first.

## 8. Risks
- **Fresh, not blind:** both indices were revised after the first results were seen.
- **Changing from 2 to 5 calls** changes the final LLM score slightly. Record it as a new decision before scoring.
- **Calibration goalkeepers** helped set the classical 0–100 scale. Flag them and repeat results without them.
- **Leftover pool:** the first sample took many long-career players. Compare with the population and use weights.
- **Four-season players are survivors,** so their stability does not describe everyone.
- **Many comparisons:** name two or three main outcomes in advance.

## 9. Steps after approval
1. Record the decisions, main outcomes and seed in the decision log.
2. Update the 2026 Ballon d'Or ranking and check all nominee matches.
3. Write new scripts; keep the first sample and its results unchanged.
4. Draw once; check balance, duplicates, group separation and four-season windows; save hashes.
5. Show you the sample summary, without scores. **Stop for your approval before paying.**
6. Run the calls over two days, with a spending stop at $12.
7. Pair with the frozen classical scores and run the analyses: main sample, repeat test, Ballon d'Or.
8. Update the article as a second, fresh sample.
