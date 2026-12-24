# LLM SELECT — methodological sensitivity analysis of the feature-selection rule

Companion to `LLM_SELECT_RESULTS_ANALYSIS.md`, which remains the record of the
execution, the Score distribution, the Score/Rank comparison and the first set of
candidate rules. Nothing in that document is superseded. This one varies the
combined Score-or-Rank rule across its two free parameters and reports what the
selection costs and keeps at each setting.

**Status: analysis only. The selection has not been applied.** No API calls were
made; every number below is derived from the completed 2026-12-22 run
(14,623 calls, $2.1487, 62.2 min, 0 errors).

---

## 1. The rule under test

A candidate is retained in its unit if it satisfies **either** criterion:

- **Score:** `llm_score_mean >= T`, with `T` in {0.30, 0.35, 0.40, 0.45, 0.50}
- **Rank:** it appears in the **top K** of **at least m** of the 5 independent
  LLM-Rank repetitions, with `K` in {10, 15} and `m` in {3, 4}

Twenty configurations, plus the five Score-only baselines. The rank clause can only
add features; it never removes one. That asymmetry was established in the previous
document: used as a veto, Rank reproducibly rejects only 9 of 765 features, because
its own repetition-to-repetition agreement (mean Spearman 0.637) is barely higher
than its agreement with Score (0.676), whereas Score agrees with itself at 0.946.

Pool: **2,890 candidates** across 24 units — 1,764 original (Configuration B) and
1,126 MALMAS-generated.

---

## 2. The sensitivity grid

| T | promotion | retained | % | orig | gen | +rank | per-unit min / med / max | min obs per feature |
|---|---|---|---|---|---|---|---|---|
| 0.30 | score only | 1937 | 67.0% | 1087 | 850 | – | 31 / 87 / 115 | 3.5 |
| 0.30 | top-10 >=4/5 | 1939 | 67.1% | 1087 | 852 | 2 | 31 / 87 / 115 | 3.5 |
| 0.30 | top-10 >=3/5 | 1945 | 67.3% | 1091 | 854 | 8 | 31 / 87 / 115 | 3.5 |
| 0.30 | top-15 >=4/5 | 1942 | 67.2% | 1087 | 855 | 5 | 31 / 87 / 115 | 3.5 |
| 0.30 | top-15 >=3/5 | 1948 | 67.4% | 1092 | 856 | 11 | 31 / 87 / 115 | 3.5 |
| 0.35 | score only | 1612 | 55.8% | 912 | 700 | – | 27 / 72 / 94 | 4.1 |
| 0.35 | top-10 >=4/5 | 1615 | 55.9% | 913 | 702 | 3 | 27 / 72 / 94 | 4.1 |
| 0.35 | top-10 >=3/5 | 1623 | 56.2% | 919 | 704 | 11 | 27 / 72 / 94 | 4.1 |
| 0.35 | top-15 >=4/5 | 1619 | 56.0% | 914 | 705 | 7 | 28 / 72 / 94 | 3.9 |
| 0.35 | top-15 >=3/5 | 1630 | 56.4% | 922 | 708 | 18 | 28 / 72 / 94 | 3.9 |
| **0.40** | score only | 1277 | 44.2% | 712 | 565 | – | 20 / 57 / 77 | 5.2 |
| **0.40** | top-10 >=4/5 | 1284 | 44.4% | 716 | 568 | 7 | 21 / 57 / 77 | 5.1 |
| **0.40** | top-10 >=3/5 | 1294 | 44.8% | 724 | 570 | 17 | 21 / 57 / 77 | 5.0 |
| **0.40** | **top-15 >=4/5** | **1292** | **44.7%** | **720** | **572** | **15** | **21 / 57 / 78** | **4.8** |
| **0.40** | top-15 >=3/5 | 1304 | 45.1% | 728 | 576 | 27 | 21 / 58 / 78 | 4.8 |
| 0.45 | score only | 963 | 33.3% | 527 | 436 | – | 15 / 42 / 65 | 7.2 |
| 0.45 | top-10 >=4/5 | 973 | 33.7% | 531 | 442 | 10 | 15 / 42 / 65 | 6.9 |
| 0.45 | top-10 >=3/5 | 984 | 34.0% | 540 | 444 | 21 | 15 / 42 / 65 | 6.8 |
| 0.45 | top-15 >=4/5 | 985 | 34.1% | 538 | 447 | 22 | 18 / 42 / 65 | 6.1 |
| 0.45 | top-15 >=3/5 | 999 | 34.6% | 547 | 452 | 36 | 18 / 42 / 65 | 6.1 |
| 0.50 | score only | 765 | 26.5% | 411 | 354 | – | 10 / 33 / 57 | 8.4 |
| 0.50 | top-10 >=4/5 | 784 | 27.1% | 418 | 366 | 19 | 11 / 34 / 57 | 8.0 |
| 0.50 | top-10 >=3/5 | 798 | 27.6% | 427 | 371 | 33 | 11 / 34 / 57 | 7.8 |
| 0.50 | top-15 >=4/5 | 805 | 27.9% | 427 | 378 | 40 | 15 / 34 / 57 | 6.9 |
| 0.50 | top-15 >=3/5 | 821 | 28.4% | 437 | 384 | 56 | 16 / 34 / 57 | 6.9 |

**The Score threshold does essentially all of the work.** Across the whole grid the
rank clause moves the total by between 2 and 56 features — at most 1.9% of the
selection. Moving T by one step moves it by 300 to 400.

**The rank clause is only active at the strict end.** It adds 2 to 11 features at
T = 0.30 and 19 to 56 at T = 0.50. This is a direct consequence of the overlap
between the two criteria: at a permissive threshold almost everything Rank likes is
already above the line, so the clause is nearly inert.

---

## 3. Per-unit retention, Score only

| unit | cand (o/g) | >=0.30 | >=0.35 | >=0.40 | >=0.45 | >=0.50 |
|---|---|---|---|---|---|---|
| classification_A/DEF/multi | 124 (90/34) | 77 · 62% (52/25) | 65 · 52% (43/22) | 48 · 39% (30/18) | 36 · 29% (20/16) | 31 · 25% (16/15) |
| classification_A/DEF/single | 116 (84/32) | 74 · 64% (48/26) | 59 · 51% (38/21) | 40 · 34% (26/14) | 23 · 20% (16/7) | 15 · 13% (11/4) |
| classification_A/FWD/multi | 140 (87/53) | 90 · 64% (51/39) | 76 · 54% (43/33) | 53 · 38% (31/22) | 41 · 29% (28/13) | 36 · 26% (24/12) |
| classification_A/FWD/single | 148 (81/67) | 92 · 62% (42/50) | 77 · 52% (37/40) | 64 · 43% (30/34) | 47 · 32% (21/26) | 38 · 26% (15/23) |
| classification_A/GK/multi | 92 (39/53) | 78 · 85% (33/45) | 65 · 71% (28/37) | 45 · 49% (18/27) | 36 · 39% (14/22) | 29 · 32% (13/16) |
| classification_A/GK/single | 38 (33/5) | 31 · 82% (26/5) | 27 · 71% (24/3) | 21 · 55% (18/3) | 15 · 39% (14/1) | 10 · 26% (9/1) |
| classification_A/MID/multi | 158 (90/68) | 106 · 67% (63/43) | 87 · 55% (54/33) | 77 · 49% (48/29) | 57 · 36% (36/21) | 45 · 28% (29/16) |
| classification_A/MID/single | 132 (84/48) | 94 · 71% (58/36) | 82 · 62% (53/29) | 68 · 52% (45/23) | 53 · 40% (34/19) | 37 · 28% (23/14) |
| classification_B/DEF/multi | 139 (90/49) | 96 · 69% (52/44) | 78 · 56% (43/35) | 65 · 47% (33/32) | 44 · 32% (24/20) | 35 · 25% (18/17) |
| classification_B/DEF/single | 144 (84/60) | 91 · 63% (48/43) | 81 · 56% (45/36) | 61 · 42% (35/26) | 43 · 30% (24/19) | 32 · 22% (18/14) |
| classification_B/FWD/multi | 133 (87/46) | 94 · 71% (50/44) | 83 · 62% (43/40) | 77 · 58% (39/38) | 65 · 49% (29/36) | 57 · 43% (28/29) |
| classification_B/FWD/single | 124 (81/43) | 87 · 70% (49/38) | 74 · 60% (41/33) | 63 · 51% (37/26) | 51 · 41% (29/22) | 45 · 36% (24/21) |
| classification_B/GK/multi | 94 (39/55) | 81 · 86% (33/48) | 74 · 79% (30/44) | 61 · 65% (23/38) | 44 · 47% (16/28) | 38 · 40% (12/26) |
| classification_B/GK/single | 71 (33/38) | 52 · 73% (27/25) | 42 · 59% (23/19) | 38 · 54% (22/16) | 27 · 38% (14/13) | 22 · 31% (12/10) |
| classification_B/MID/multi | 121 (90/31) | 91 · 75% (64/27) | 85 · 70% (58/27) | 77 · 64% (50/27) | 64 · 53% (38/26) | 54 · 45% (30/24) |
| classification_B/MID/single | 107 (84/23) | 73 · 68% (59/14) | 67 · 63% (55/12) | 64 · 60% (53/11) | 52 · 49% (44/8) | 41 · 38% (33/8) |
| market_value/DEF/multi | 163 (90/73) | 99 · 61% (41/58) | 69 · 42% (27/42) | 45 · 28% (15/30) | 34 · 21% (13/21) | 25 · 15% (9/16) |
| market_value/DEF/single | 130 (84/46) | 66 · 51% (37/29) | 47 · 36% (26/21) | 29 · 22% (16/13) | 19 · 15% (9/10) | 15 · 12% (8/7) |
| market_value/FWD/multi | 138 (87/51) | 87 · 63% (45/42) | 74 · 54% (39/35) | 64 · 46% (32/32) | 45 · 33% (23/22) | 38 · 28% (19/19) |
| market_value/FWD/single | 148 (81/67) | 81 · 55% (41/40) | 69 · 47% (35/34) | 54 · 36% (27/27) | 39 · 26% (18/21) | 25 · 17% (12/13) |
| market_value/GK/multi | 72 (39/33) | 52 · 72% (29/23) | 38 · 53% (19/19) | 29 · 40% (14/15) | 25 · 35% (11/14) | 19 · 26% (9/10) |
| market_value/GK/single | 59 (33/26) | 42 · 71% (25/17) | 29 · 49% (17/12) | 20 · 34% (11/9) | 15 · 25% (10/5) | 12 · 20% (8/4) |
| market_value/MID/multi | 167 (90/77) | 115 · 69% (59/56) | 94 · 56% (46/48) | 72 · 43% (31/41) | 59 · 35% (24/35) | 45 · 27% (17/28) |
| market_value/MID/single | 132 (84/48) | 88 · 67% (55/33) | 70 · 53% (45/25) | 42 · 32% (28/14) | 29 · 22% (18/11) | 21 · 16% (14/7) |
| **TOTAL** | **2890 (1764/1126)** | **1937 · 67% (1087/850)** | **1612 · 56% (912/700)** | **1277 · 44% (712/565)** | **963 · 33% (527/436)** | **765 · 26% (411/354)** |

The spread across units is the calibration problem documented in the previous
analysis, and it persists at every threshold. At T = 0.40 retention runs from
**22%** (`market_value/DEF/single`) to **65%** (`classification_B/GK/multi`) — a
single global threshold therefore selects far more aggressively for market value
than for goalkeeper classification. The ordering is stable across T, which is the
useful property: the threshold shifts the whole distribution without reshuffling
which units are treated strictly.

By objective, at T = 0.40 with top-15 >=4/5: classification A retains 45%,
classification B 55%, market value 35%.

---

## 4. What the Rank clause adds beyond Score alone

Totals of features added, by configuration:

| T | top-10 >=4/5 | top-10 >=3/5 | top-15 >=4/5 | top-15 >=3/5 |
|---|---|---|---|---|
| 0.30 | 2 | 8 | 5 | 11 |
| 0.35 | 3 | 11 | 7 | 18 |
| 0.40 | **7** | 17 | **15** | 27 |
| 0.45 | 10 | 21 | 22 | 36 |
| 0.50 | 19 | 33 | 40 | 56 |

The choice between `m >= 4` and `m >= 3` is not a matter of degree. It decides
whether a known Rank failure mode enters the selection.

**The `>= 4/5` promotions are coherent.** At T = 0.40, top-15 >=4/5 adds 15
features, and they fall into exactly the two Score blind spots identified earlier:

| unit | feature | score | in top-15 |
|---|---|---|---|
| classification_A/GK/multi | `Conceded goals per 90_s1` | 0.350 | 4/5 |
| classification_A/GK/multi | `xG against per 90_s1` | 0.320 | 4/5 |
| classification_B/GK/multi | `Conceded goals per 90_s1` | 0.350 | 5/5 |
| classification_B/GK/multi | `xG against per 90_s1` | 0.350 | 5/5 |
| classification_B/GK/multi | `xg_against_per_shot_faced_obs` (gen) | 0.364 | 4/5 |
| classification_B/GK/multi | `save_rate_recent_vs_career_gap` (gen) | 0.280 | 5/5 |
| classification_A/GK/single | `Shots against per 90` | 0.340 | 5/5 |
| classification_A/GK/single | `height` | 0.360 | 5/5 |
| classification_A/FWD/single | `age` | 0.390 | 4/5 |
| classification_A/MID/single | `age` | 0.360 | 4/5 |
| classification_B/MID/single | `prime_age_flag` (gen) | 0.290 | 5/5 |
| classification_B/FWD/single | `log_mv_end_z_within_tier_club_tier` (gen) | 0.250 | 4/5 |
| classification_B/MID/multi | `goals_over_xg_observed` (gen) | 0.258 | 4/5 |
| market_value/GK/single | `age_prime_distance_sq` (gen) | 0.394 | 5/5 |
| market_value/MID/single | `age_distance_from_peak` (gen) | 0.254 | 5/5 |

Every one is defensible on football grounds: goals and expected goals conceded for
a goalkeeper, shot volume faced as the context those rates need, goalkeeper height,
and age for a player-development target. These are features LLM-Score
systematically under-rates — it reads a goals-against rate as a team outcome rather
than a goalkeeper attribute — and that LLM-Rank puts in the top 15 unanimously or
near-unanimously.

**The `>= 3/5` promotions are not.** Dropping to 3 of 5 at T = 0.40 adds 12 more
features, and **8 of them are a single known artefact**:

| unit | feature | score | top-15 in |
|---|---|---|---|
| classification_A/DEF/single | `xG per 90` | 0.194 | 3/5 |
| classification_A/DEF/single | `Goals per 90` | 0.204 | 3/5 |
| classification_A/DEF/single | `Through passes per 90` | 0.212 | 3/5 |
| classification_A/DEF/single | `xA per 90` | 0.212 | 3/5 |
| classification_A/DEF/single | `Assists per 90` | 0.258 | 3/5 |
| classification_A/DEF/single | `Key passes per 90` | 0.310 | 3/5 |
| classification_A/DEF/single | `Shot assists per 90` | 0.310 | 3/5 |
| classification_A/DEF/single | `Smart passes per 90` | 0.310 | 3/5 |

These are attacking output metrics being promoted **for defenders**, every one of
them at exactly 3 of 5. They come from the bimodality documented in the previous
analysis: repetitions 1 and 3 of `classification_A/DEF/single` ranked valuation and
playing-time features at the top, while repetitions 2, 4 and 5 ranked attacking
output at the top. The split is 3-2, so `m >= 3` admits the minority frame wholesale
and `m >= 4` excludes all of it. LLM-Score shows no such flipping on that unit
(repetition agreement 0.930) and rates all eight between 0.19 and 0.31.

`m >= 4` is therefore not a tuning preference but a reproducibility gate: it is the
smallest majority that a 3-2 bimodal split cannot pass.

---

## 5. Professional, economic, contextual and historical content

Features were classified on the feature **name** (after stripping normalisation
references such as `_within_tier` and `_tier_zscore`), with professional
sub-categories taken from the `Category:` line of the metric dictionary. Pool:
professional 2,166, contextual 491, economic 233; separately, 472 are
history-derived. Method and its limits are in section 9.

### 5.1 Retention by domain

| T | professional | economic | contextual | history-derived | professional share of vector |
|---|---|---|---|---|---|
| 0.30 | 1338 (62%) | 211 (91%) | 388 (79%) | 387 (82%) | 69% |
| 0.35 | 1067 (49%) | 197 (85%) | 348 (71%) | 326 (69%) | 66% |
| **0.40** | **794 (37%)** | **182 (78%)** | **301 (61%)** | **279 (59%)** | **62%** |
| 0.45 | 537 (25%) | 170 (73%) | 256 (52%) | 222 (47%) | 56% |
| 0.50 | 397 (18%) | 148 (64%) | 220 (45%) | 189 (40%) | 52% |

**The threshold is not domain-neutral.** Economic features survive at 64% even at
the strictest setting while professional metrics fall to 18%. Tightening the
threshold does not uniformly shrink the vector — it progressively converts it from
a football description into a valuation-and-context description.

This matters most for the market-value objective, where the professional share of
the retained vector is:

| T | classification A | classification B | market value |
|---|---|---|---|
| 0.30 | 72% | 72% | 63% |
| 0.35 | 71% | 71% | 55% |
| **0.40** | **68%** | **70%** | **43%** |
| 0.45 | 64% | 65% | 33% |
| 0.50 | 59% | 61% | **28%** |

At T = 0.50 a market-value vector is **72% valuation, age and context** — the model
would be predicting value change largely from value level, age and club tier. At
T = 0.40 professional content is still 43%. This is the single strongest argument
in the grid against the strict end.

### 5.2 Professional sub-categories (metric-dictionary originals)

| category | pool | >=0.30 | >=0.35 | >=0.40 | >=0.45 | >=0.50 |
|---|---|---|---|---|---|---|
| Passing volume, accuracy and range | 348 | 227 (65%) | 174 (50%) | 117 (34%) | 60 (17%) | 29 (8%) |
| Chance creation | 234 | 164 (70%) | 141 (60%) | 113 (48%) | 89 (38%) | 70 (30%) |
| Finishing and shot volume | 150 | 74 (49%) | 71 (47%) | 62 (41%) | 46 (31%) | 35 (23%) |
| **Crossing** | 144 | **4 (3%)** | **0** | **0** | **0** | **0** |
| Progression | 108 | 103 (95%) | 94 (87%) | 66 (61%) | 50 (46%) | 35 (32%) |
| Duels | 108 | 78 (72%) | 56 (52%) | 39 (36%) | 19 (18%) | 11 (10%) |
| Defensive actions | 90 | 50 (56%) | 41 (46%) | 28 (31%) | 12 (13%) | 11 (12%) |
| **Aerial play** | 48 | 17 (35%) | 8 (17%) | 5 (10%) | 1 (2%) | **0** |
| Goalkeeping | 48 | 41 (85%) | 29 (60%) | 23 (48%) | 17 (35%) | 13 (27%) |
| **Discipline and fouls** | 48 | 9 (19%) | 6 (12%) | 1 (2%) | **0** | **0** |
| Dribbling | 36 | 24 (67%) | 24 (67%) | 22 (61%) | 14 (39%) | 7 (19%) |
| Provider composites | 24 | 18 (75%) | 16 (67%) | 14 (58%) | 11 (46%) | 9 (38%) |

### 5.3 Position-relevant content

Retention of the categories that define each position:

| position | category | pool | >=0.30 | >=0.35 | >=0.40 | >=0.45 | >=0.50 |
|---|---|---|---|---|---|---|---|
| DEF | Defensive actions | 36 | 89% | 75% | **53%** | 33% | 31% |
| DEF | Duels | 36 | 67% | 61% | **53%** | 33% | 25% |
| DEF | Aerial play | 12 | 100% | 67% | **42%** | 8% | **0%** |
| FWD | Finishing and shot volume | 54 | 80% | 78% | 72% | 63% | 61% |
| FWD | Chance creation | 78 | 88% | 78% | 64% | 42% | 29% |
| FWD | Aerial play | 12 | **0%** | 0% | 0% | 0% | 0% |
| MID | Passing volume, accuracy and range | 96 | 79% | 65% | **50%** | 35% | 22% |
| MID | Progression | 36 | 100% | 97% | 86% | 72% | 58% |
| MID | Chance creation | 78 | 90% | 88% | 79% | 72% | 60% |
| GK | Goalkeeping | 48 | 85% | 60% | **48%** | 35% | 27% |

**The professional-content cliff sits between 0.40 and 0.45.** Defender aerial play
falls 42% -> 8%, defender duels and defensive actions both 53% -> 33%, midfield
passing 50% -> 35%, goalkeeping 48% -> 35%. T = 0.40 is the last setting at which
each position retains roughly half of its defining metric family.

### 5.4 Economic and contextual originals

Retention of the named columns, as a count of the units where the column exists:

| column | in units | >=0.30 | >=0.35 | >=0.40 | >=0.45 | >=0.50 | median score |
|---|---|---|---|---|---|---|---|
| `mv_end_eur` | 16 | 16 | 16 | 16 | 16 | 16 | 0.814 |
| `mv_start_eur` | 16 | 16 | 16 | 16 | 16 | 16 | 0.804 |
| `mv_season_end_eur` | 8 | 8 | 8 | 8 | 8 | 8 | 0.746 |
| `mv_season_start_eur` | 8 | 8 | 8 | 8 | 8 | 7 | 0.572 |
| `club_tier` | 24 | 24 | 24 | 24 | 24 | 24 | 0.701 |
| `minutes` | 24 | 24 | 24 | 24 | 24 | 24 | 0.716 |
| `tier` | 24 | 24 | 24 | 24 | 24 | 23 | 0.674 |
| `matches` | 24 | 24 | 24 | 24 | 23 | 22 | 0.644 |
| `age` | 24 | 24 | 24 | **21** | 21 | **19** | 0.702 |
| `tm_prior_max_fee_eur` | 12 | 12 | 12 | 12 | 12 | 12 | 0.636 |
| `tm_prior_last_paid_fee_eur` | 12 | 12 | 12 | 12 | 12 | 10 | 0.609 |
| `tm_prior_paid_transfer_count` | 12 | 12 | 11 | 8 | 7 | 5 | 0.465 |
| `tm_prior_move_count` | 12 | 12 | 8 | **0** | 0 | 0 | 0.360 |
| `inj_max_days` | 18 | 18 | 12 | 7 | 4 | 1 | 0.347 |
| `inj_days_out` | 17 | 17 | 13 | 8 | 6 | 4 | 0.350 |
| `inj_count` | 16 | 16 | 11 | 8 | 3 | **0** | 0.337 |
| `height` | 8 | 8 | 5 | 2 | 0 | 0 | 0.218 |
| `tm_prior_max_fee_date` | 24 | **0** | 0 | 0 | 0 | 0 | 0.198 |
| `foot` | 24 | **0** | 0 | 0 | 0 | 0 | 0.037 |
| `pos_primary` | 24 | **0** | 0 | 0 | 0 | 0 | 0.041 |

Three observations. **Valuation and club context are unconditionally retained** at
every setting. **The injury block degrades steadily** and is effectively gone by
0.50. **`foot` and `pos_primary` never survive anywhere** — at median scores of
0.037 and 0.041 the model treats them as near-useless; `pos_primary` is in fact
constant within a position unit, so this is correct, but it is worth noting that
the Rank clause never rescues them either.

---

## 6. Features lost under stricter settings, recovered under looser ones

### 6.1 What each relaxation step buys

| step | recovered | orig / gen | domains | leading professional categories |
|---|---|---|---|---|
| 0.50 -> 0.45 | 198 | 116 / 82 | prof 140, ctx 36, econ 22 | Passing 31, Chance creation 19, Progression 15, Finishing 11, Duels 8 |
| 0.45 -> 0.40 | 314 | 185 / 129 | prof 257, ctx 45, econ 12 | Passing 57, Chance creation 24, Duels 20, Finishing 16, Progression 16 |
| 0.40 -> 0.35 | 335 | 200 / 135 | prof 273, ctx 49, econ 13 | Passing 57, Progression 28, Chance creation 28, Duels 17, Defensive actions 13 |
| 0.35 -> 0.30 | 325 | 175 / 150 | prof 271, ctx 40, econ 14 | Passing 53, Chance creation 23, Duels 22, Goalkeeping 12, Progression 9 |

Every step is dominated by professional content, and passing is the largest block
at every step — a consequence of passing being both the largest category (348) and
one the model scores close to the threshold band.

### 6.2 Named examples

**Recovered at 0.45 (excluded at 0.50):**

- `Non-penalty goals per 90` — 0.480, `classification_B/MID/single`
- `Passes to penalty area per 90_s1` — 0.470, `classification_A/FWD/multi`
- `completed_progressive_passes_per_90` (gen) — 0.470, `classification_A/FWD/single`
- `Short / medium passes per 90_s1` — 0.460, `classification_A/DEF/multi`
- `Accurate smart passes, %` — 0.454, `classification_A/MID/single`
- `Long passes per 90` — 0.450, `classification_A/DEF/single`

**Recovered at 0.40 (excluded at 0.45):**

- `Dribbles per 90_s1` — 0.434
- `Defensive duels per 90_s1` — 0.434
- `Accelerations per 90` — 0.430
- `Forward passes per 90` — 0.428
- `dribbles_per90_trend_slope` (gen) — 0.418
- `accurate_final_third_passes_per_90_s1` (gen) — 0.412
- `Interceptions per 90_s1` — 0.404

**Recovered at 0.35 (excluded at 0.40):**

- `two_way_duel_ratio_s1` (gen) — 0.390
- `Accurate short / medium passes, %_s1` — 0.384
- `Passes per 90` — 0.380
- `accurate_long_passes_per_90` (gen) — 0.360

**Recovered at 0.30 (excluded at 0.35):**

- `Sliding tackles per 90_s1` — 0.340
- `xg_against_per90_observed_mean` (gen) — 0.310
- `Average long pass length, m` — 0.310

The judgement this grid asks for is visible in these lists. Between 0.50 and 0.45
the rule is discarding non-penalty goals for midfielders and progressive passing
for forwards. Between 0.45 and 0.40 it is discarding interceptions and defensive
duels for defenders. Below 0.40 the recoveries become harder to defend —
`Passes per 90` as a raw volume count, and tackle counts that are known to be
confounded by possession share.

### 6.3 What no setting recovers

Three categories are not reachable by any configuration in this grid:

| category | n | median | max score anywhere | ever top-15 in >=3/5 |
|---|---|---|---|---|
| Crossing | 144 | 0.190 | **0.320** | **0** |
| Aerial play | 48 | 0.249 | 0.474 | **0** |
| Discipline and fouls | 48 | 0.200 | 0.414 | **0** |

**Crossing is the clearest systematic blind spot in the entire run.** No crossing
feature anywhere in 2,890 candidates scores above 0.320, and no crossing feature is
ever ranked in a top 15. The suppression is uniform across positions (DEF median
0.195, FWD 0.184, MID 0.196), so it is not a position-sensitivity effect — the
model simply rates crossing as low-value for every target. The highest-scoring
crossing features are `Deep completed crosses per 90` (0.320) and
`Crosses per 90_s1` (0.300). Even at T = 0.30 only 4 of 144 survive, and at 0.35
none do.

Forward aerial play is equally absolute: 0 of 12 retained at **every** threshold
including 0.30.

This is a limitation of the method, not of the threshold. It should be declared as
such in the write-up rather than worked around, since working around it would mean
overriding the LLM's judgement with our own and would compromise the independence
of the innovative arm.

---

## 7. Sample-size constraint

Observations per selected feature, under `score >= T OR top-15 in >=4/5`:

| | 0.30 | 0.35 | 0.40 | 0.45 | 0.50 |
|---|---|---|---|---|---|
| minimum across classification units | 3.5 | 3.9 | **4.8** | 6.1 | 6.9 |
| units below 10 observations per feature | 8 | 8 | **6** | 5 | 4 |

The binding units are the small goalkeeper and single-setting cells —
`classification_A/GK/single` (110 rows), `classification_B/GK/multi` (319),
`classification_A/GK/multi` (330), `classification_A/FWD/single` (398). Market-value
units are unconstrained throughout (190 to 2,355 observations per feature even at
the strictest setting).

At T = 0.40 the tightest unit carries **23 features over 110 rows**. That is thin
for an unregularised model and acceptable for a regularised one. It is the main
cost of choosing 0.40 over 0.45, and it argues for keeping regularisation in the
downstream estimators rather than for raising the threshold — raising it to 0.45
buys 1.3 observations per feature at the price of the position-relevant content
documented in section 5.3.

---

## 8. Recommendation

**Retain a feature if `llm_score_mean >= 0.40` OR it appears in the top 15 of at
least 4 of the 5 LLM-Rank repetitions.**

**1,292 of 2,890 features (44.7%) — 720 original, 572 generated.** The rank clause
contributes 15 of them.

Per unit (+rank = features admitted by the rank clause alone; obs/feat = rows per selected feature):

| unit | cand | retained | % | orig | gen | +rank | prof | econ | ctx | hist | obs/feat |
|---|---|---|---|---|---|---|---|---|---|---|---|
| classification_A/DEF/multi | 124 | **48** | 39% | 30 | 18 | 0 | 27 | 9 | 12 | 15 | 41 |
| classification_A/DEF/single | 116 | **40** | 34% | 26 | 14 | 0 | 31 | 4 | 5 | 0 | 16 |
| classification_A/FWD/multi | 140 | **53** | 38% | 31 | 22 | 0 | 31 | 11 | 11 | 19 | 23 |
| classification_A/FWD/single | 148 | **65** | 44% | 31 | 34 | 1 | 50 | 7 | 8 | 0 | 6 |
| classification_A/GK/multi | 92 | **47** | 51% | 20 | 27 | 2 | 23 | 8 | 16 | 21 | 7 |
| classification_A/GK/single | 38 | **23** | 61% | 20 | 3 | 2 | 15 | 2 | 6 | 0 | 5 |
| classification_A/MID/multi | 158 | **77** | 49% | 48 | 29 | 0 | 55 | 8 | 14 | 28 | 21 |
| classification_A/MID/single | 132 | **69** | 52% | 46 | 23 | 1 | 54 | 4 | 11 | 0 | 8 |
| classification_B/DEF/multi | 139 | **65** | 47% | 33 | 32 | 0 | 40 | 12 | 13 | 30 | 29 |
| classification_B/DEF/single | 144 | **61** | 42% | 35 | 26 | 0 | 43 | 7 | 11 | 0 | 19 |
| classification_B/FWD/multi | 133 | **77** | 58% | 39 | 38 | 0 | 51 | 11 | 15 | 30 | 15 |
| classification_B/FWD/single | 124 | **64** | 52% | 37 | 27 | 1 | 50 | 6 | 8 | 0 | 11 |
| classification_B/GK/multi | 94 | **65** | 69% | 25 | 40 | 4 | 36 | 11 | 18 | 33 | 5 |
| classification_B/GK/single | 71 | **38** | 54% | 22 | 16 | 0 | 21 | 5 | 12 | 0 | 6 |
| classification_B/MID/multi | 121 | **78** | 64% | 50 | 28 | 1 | 64 | 5 | 9 | 24 | 19 |
| classification_B/MID/single | 107 | **65** | 61% | 53 | 12 | 1 | 56 | 2 | 7 | 0 | 14 |
| market_value/DEF/multi | 163 | **45** | 28% | 15 | 30 | 0 | 13 | 10 | 22 | 24 | 1361 |
| market_value/DEF/single | 130 | **29** | 22% | 16 | 13 | 0 | 6 | 8 | 15 | 0 | 566 |
| market_value/FWD/multi | 138 | **64** | 46% | 32 | 32 | 0 | 40 | 5 | 19 | 23 | 632 |
| market_value/FWD/single | 148 | **54** | 36% | 27 | 27 | 0 | 29 | 10 | 15 | 0 | 227 |
| market_value/GK/multi | 72 | **29** | 40% | 14 | 15 | 0 | 4 | 10 | 15 | 12 | 423 |
| market_value/GK/single | 59 | **21** | 36% | 11 | 10 | 1 | 6 | 5 | 10 | 0 | 190 |
| market_value/MID/multi | 167 | **72** | 43% | 31 | 41 | 0 | 34 | 17 | 21 | 23 | 681 |
| market_value/MID/single | 132 | **43** | 33% | 28 | 15 | 1 | 23 | 6 | 14 | 0 | 321 |
| **TOTAL** | **2890** | **1292** | **44.7%** | **720** | **572** | **15** | **802** | **183** | **307** | **282** | – |

### Why 0.40

1. **It is anchored in the data, not chosen for a target count.** The pool mean is
   0.389 and the median 0.374. T = 0.40 is "at or above the average usefulness the
   model assigned to this candidate pool" — a property of the observed
   distribution, not an arbitrary cut. The Score distribution is unimodal and
   smooth with no gap or elbow (308 distinct values over 2,890 candidates), so no
   threshold is suggested by its shape; the pool mean is the most defensible
   available anchor.
2. **It is the last setting before the professional-content cliff** (section 5.3):
   defender aerial play 42% -> 8%, defender duels and defensive actions 53% -> 33%,
   midfield passing 50% -> 35%, goalkeeping 48% -> 35% on the step to 0.45.
3. **It keeps the market-value vectors recognisably about football** — 43%
   professional content, against 33% at 0.45 and 28% at 0.50.
4. **It is still a real selection.** It removes 55% of the pool. T = 0.35 and 0.30
   retain 56% and 67%, which is closer to passing the pool through than selecting
   from it, and 0.30 admits raw volume counts and possession-confounded tackle
   counts (section 6.2).
5. **It respects the sample-size floor** at 4.8 observations per feature in the
   tightest unit, with regularisation downstream.

### Why top-15 and >= 4 of 5

- **`m >= 4` is a reproducibility gate, not a preference.** It is the smallest
  majority a 3-2 bimodal split cannot pass, and it is exactly what keeps the eight
  `classification_A/DEF/single` attacking metrics out (section 4). Admitting
  attacking output for defenders at scores of 0.19 to 0.26 would be visible in the
  write-up and indefensible.
- **`K = 15` over `K = 10`** doubles the yield (15 against 7) while adding only
  coherent features: `age` for two development units, goalkeeper `height` and
  `Shots against per 90`, and two generated goalkeeper shot-quality features. Both
  settings exclude the bimodal artefact; 15 simply recovers more of the genuine
  Score blind spot.
- **The clause is cheap and bounded.** 15 features, 1.2% of the selection. It is
  worth including because of *which* features they are — goals and expected goals
  conceded for goalkeepers, and age for development targets — not because of how
  many.

### What the rank clause is for, stated plainly

LLM-Score reads each feature in isolation and under-rates two things: metrics whose
value depends on the unit's target (age matters enormously for a development
classification and little for a one-season valuation change) and metrics that read
as team outcomes but are position attributes (goals conceded for a goalkeeper).
LLM-Rank sees all candidates at once and corrects both, which is the mechanism
LLM-Select's authors claim for it. It is unreliable as a ranking — repetition
agreement 0.637, degrading with candidate count (corr = -0.608) — so it is used
only where it is reliable: as a near-unanimous promotion signal, never as a veto.

---

## 9. Limitations

These belong in the write-up alongside the rule.

1. **One global threshold across heterogeneous units.** Retention at T = 0.40 runs
   from 22% to 65% across the 24 units (section 3). The threshold is applied to
   scores that were produced by independent per-unit calls, and nothing in the
   protocol forces those scales to be comparable. The alternative — a per-unit
   threshold set at each unit's own mean score — equalises retention by
   construction but makes the criterion depend on the composition of each candidate
   pool, so a unit stuffed with weak candidates would retain weak candidates. A
   single global threshold is the more defensible of the two and its unequal effect
   is a declared limitation rather than a hidden one.
2. **0.40 is close to the pool mean, and the pool mean is partly a prompt
   artefact.** The scoring prompt instructs: *"Use 0.0 for a feature of no use and
   1.0 for a feature of the highest possible use. Use the full range; do not cluster
   your answers."* The observed mean of 0.389 reflects both the candidates and that
   anchoring. The threshold therefore inherits a dependency on prompt wording that
   a count-based rule would not have — but a count-based rule would require
   prescribing a feature count, which this workstream has ruled out.
3. **Crossing, forward aerial play and discipline are unrecoverable** (section 6.3).
   No configuration in the grid retains them. The resulting vectors have no crossing
   information at all.
4. **Thin units.** `classification_A/GK/single` carries 23 features over 110 rows.
   Downstream estimators must be regularised; an unregularised fit on that unit is
   not supportable.
5. **Missingness.** 24 features in the selection exceed 20% missing, 6 exceed 50%
   and 1 exceeds 80%. The worst are the career-peak transfer-fee family
   (`valuation_to_career_peak_ratio_s1` and relatives, around 75% missing), which
   score well because they are professionally meaningful but are observed only for
   players with a recorded transfer fee. Missingness was not a selection criterion
   and should be handled at modelling time.
6. **The category taxonomy is a post-hoc heuristic**, built for this analysis only.
   Domain is decided on the feature name after stripping normalisation references;
   professional sub-categories come from the metric dictionary's `Category:` line;
   temporal class uses the declared `min_slots_required` where the provenance text
   is parseable, with the constraint that single-setting units cannot be
   history-derived. It is adequate for measuring which kinds of content survive a
   threshold. It is not a validated ontology and should not be reported as one.
7. **The rank clause rests on 5 repetitions.** `m >= 4` means 4 of 5. The gate's
   behaviour on a 3-2 split is the reason it is set at 4, but with 5 repetitions
   the distinction between "4 of 5" and "3 of 5" is a single observation.
   Robustness of the Score component was checked (Jaccard 0.918 between the 5-rep
   and all ten 3-rep subsets at the 0.50 cut); the rank clause was not
   re-sampled in the same way.

---

## 10. Not implemented

No selection has been applied. No candidate dataset has been filtered, no file
under `outputs/selection/llm_select/data/` has been modified, and no downstream
model has been trained. `LLM_SELECT_RESULTS.csv` and all 240 per-repetition result
files are unchanged.

On approval, applying the rule means writing a `selected` column alongside the
existing columns of `LLM_SELECT_RESULTS.csv` and materialising per-unit selected
candidate matrices. The classical arm was not consulted at any point in deriving
this rule, and no threshold or count was taken from it.

### Reproduction

All figures regenerate from the committed artefacts:

- `outputs/selection/llm_select/LLM_SELECT_RESULTS.csv` — 2,890 rows
- `outputs/selection/llm_select/results/<obj>/<POS>_<set>/rank_rep{1..5}.json` and
  `score_rep{1..5}.json` — 240 files
- `outputs/selection/llm_select/candidate_summary.csv` — row counts per unit
- `outputs/malmas/<obj>/<POS>_<set>/provenance.csv` — generated-feature provenance
- `FEATURE_DEFINITIONS.csv` — metric dictionary categories

The rank-promotion counts are the only derived quantity not present in
`LLM_SELECT_RESULTS.csv`: for each unit and each K in {10, 15}, the number of the 5
`rank_rep*.json` files whose `ranking` list contains the feature within its first K
entries.

---

## 11. Outcome (2026-12-23)

**The approved rule is `score >= 0.35 OR top-15 in >= 4 of 5` — 1,619 features
(56.0%), 914 original and 705 generated, 7 by Rank promotion alone.**

This is one threshold step more permissive than section 8's recommendation of
0.40. The approving judgement was that 0.40 still sacrificed too much feature
diversity, and the grid supports that reading: 0.35 raises passing retention from
34% to 50%, progression from 61% to 87% and defensive actions from 31% to 46%,
and keeps the market-value vectors at 55% professional content rather than 43%.
The cost is the sample-size floor — minimum 3.9 observations per feature rather
than 4.8, and 8 units rather than 6 below 10 — which transfers to the downstream
estimators as a regularisation requirement.

**Everything in sections 1 to 10 stands as the evidence base and is unmodified.**
The analysis recommended 0.40; 0.35 was approved; both are recorded. The rank
clause (top-15, `>= 4/5`) was adopted exactly as recommended, for the reasons in
section 4.

Implementation, materialised datasets and validation:
`FINAL_SELECTION_REPORT.md`.
