# LLM SELECT - results analysis and proposed selection rule

Written 2026-12-23. Analysis only: **no selection has been applied.** No API call
was made for this analysis; everything below is computed from the persisted run
artefacts under `outputs/selection/llm_select/results/`.

---

## 0. Execution record

| | |
|---|---|
| model | `claude-haiku-5-5`, effort low, no temperature sent, streaming |
| repetitions | 5 x LLM-Score, 5 x LLM-Rank, per unit; no LLM-Seq |
| calls | 14,623 |
| tokens | 8,980,254 in / 2,501,304 out |
| spend | **$2.1487** (budget cap $6.00) |
| wall clock | **3,731 s = 62.2 min** |
| finished | 2026-12-22 22:23 |

Projection before the run was ~1.5 h expected with a ~3.5 h conservative bound;
the measured 1.04 h came in under both.

**Integrity re-verified from disk for this analysis:**

- 120 score files, 120 rank files - 24 units x 5 repetitions x 2 methods.
- Every score file: all candidates scored, every score inside [0,1], **zero API
  errors** across all 120 files.
- Every ranking: a **complete permutation**, each candidate exactly once.
- Ranking stage used: **69 initial, 49 informed retry, 2 constrained repair.**
  Without the escalation built after the pilot failure, 51 of 120 production
  rankings (42.5%) would have been incomplete.
- Score wall time 2,708 s over 14,450 calls; rank wall time 1,022 s over 120+
  calls including retries.

---

## 1. LLM-Score

### 1.1 Distribution

Over all 2,890 candidates: mean 0.389, SD 0.180, median 0.374, range
0.020-0.924, 308 distinct values. The distribution is unimodal and smooth - it
has **no natural gap or elbow**, so no threshold can be read off the shape of
the histogram. Any cut must be justified semantically, not geometrically.

| score band | generated | original | total | cumulative % at or above |
|---|---|---|---|---|
| 0.00-0.05 | 0 | 34 | 34 | 100.0 |
| 0.05-0.10 | 2 | 19 | 21 | 98.8 |
| 0.10-0.15 | 32 | 118 | 150 | 98.1 |
| 0.15-0.20 | 45 | 193 | 238 | 92.9 |
| 0.20-0.25 | 96 | 222 | 318 | 84.7 |
| 0.25-0.30 | 127 | 133 | 260 | 73.7 |
| 0.30-0.35 | 137 | 163 | 300 | 64.7 |
| 0.35-0.40 | 131 | 184 | 315 | 54.3 |
| 0.40-0.45 | 134 | 188 | 322 | 43.4 |
| 0.45-0.50 | 84 | 114 | 198 | 32.2 |
| 0.50-0.55 | 78 | 89 | 167 | 25.4 |
| 0.55-0.60 | 84 | 67 | 151 | 19.6 |
| 0.60-0.65 | 56 | 65 | 121 | 14.4 |
| 0.65-0.70 | 51 | 49 | 100 | 10.2 |
| 0.70-0.75 | 46 | 62 | 108 | 6.7 |
| 0.75-0.80 | 16 | 33 | 49 | 3.0 |
| 0.80-0.85 | 7 | 24 | 31 | 1.3 |
| 0.85-0.90 | 0 | 4 | 4 | 0.2 |
| 0.90-0.95 | 0 | 3 | 3 | 0.1 |

Mean score of generated features **0.419** vs original **0.370**. MALMAS output
is therefore not scored as filler: it is rated slightly *higher* on average than
the approved original metrics, while the extreme top of each unit remains
dominated by originals (market-value level, club tier, minutes).

### 1.2 Per-unit distribution and retention

| unit | n | orig/gen | min | p25 | median | p75 | max | >=0.30 | >=0.40 | >=0.50 | >=0.60 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| classification_A/DEF/multi | 124 | 90/34 | 0.03 | 0.21 | 0.36 | 0.49 | 0.81 | 77 | 48 | 31 | 17 |
| classification_A/DEF/single | 116 | 84/32 | 0.02 | 0.21 | 0.35 | 0.44 | 0.78 | 74 | 40 | 15 | 6 |
| classification_A/FWD/multi | 140 | 87/53 | 0.03 | 0.22 | 0.36 | 0.50 | 0.80 | 90 | 53 | 36 | 17 |
| classification_A/FWD/single | 148 | 81/67 | 0.03 | 0.23 | 0.37 | 0.50 | 0.80 | 92 | 64 | 38 | 21 |
| classification_A/GK/multi | 92 | 39/53 | 0.03 | 0.33 | 0.40 | 0.55 | 0.81 | 78 | 45 | 29 | 19 |
| classification_A/GK/single | 38 | 33/5 | 0.03 | 0.32 | 0.42 | 0.51 | 0.80 | 31 | 21 | 10 | 8 |
| classification_A/MID/multi | 158 | 90/68 | 0.04 | 0.25 | 0.39 | 0.52 | 0.80 | 106 | 77 | 45 | 23 |
| classification_A/MID/single | 132 | 84/48 | 0.02 | 0.26 | 0.40 | 0.51 | 0.80 | 94 | 68 | 37 | 20 |
| classification_B/DEF/multi | 139 | 90/49 | 0.02 | 0.24 | 0.38 | 0.49 | 0.84 | 96 | 65 | 35 | 20 |
| classification_B/DEF/single | 144 | 84/60 | 0.02 | 0.24 | 0.37 | 0.47 | 0.84 | 91 | 61 | 32 | 18 |
| classification_B/FWD/multi | 133 | 87/46 | 0.04 | 0.26 | 0.43 | 0.60 | 0.84 | 94 | 77 | 57 | 35 |
| classification_B/FWD/single | 124 | 81/43 | 0.04 | 0.25 | 0.40 | 0.55 | 0.83 | 87 | 63 | 45 | 25 |
| classification_B/GK/multi | 94 | 39/55 | 0.03 | 0.36 | 0.44 | 0.64 | 0.82 | 81 | 61 | 38 | 27 |
| classification_B/GK/single | 71 | 33/38 | 0.04 | 0.29 | 0.40 | 0.54 | 0.82 | 52 | 38 | 22 | 11 |
| classification_B/MID/multi | 121 | 90/31 | 0.04 | 0.30 | 0.45 | 0.62 | 0.84 | 91 | 77 | 54 | 32 |
| classification_B/MID/single | 107 | 84/23 | 0.02 | 0.25 | 0.44 | 0.59 | 0.84 | 73 | 64 | 41 | 24 |
| market_value/DEF/multi | 163 | 90/73 | 0.05 | 0.22 | 0.31 | 0.41 | 0.92 | 99 | 45 | 25 | 15 |
| market_value/DEF/single | 130 | 84/46 | 0.04 | 0.21 | 0.30 | 0.39 | 0.88 | 66 | 29 | 15 | 6 |
| market_value/FWD/multi | 138 | 87/51 | 0.04 | 0.22 | 0.38 | 0.52 | 0.92 | 87 | 64 | 38 | 22 |
| market_value/FWD/single | 148 | 81/67 | 0.04 | 0.21 | 0.32 | 0.46 | 0.89 | 81 | 54 | 25 | 12 |
| market_value/GK/multi | 72 | 39/33 | 0.03 | 0.28 | 0.35 | 0.50 | 0.89 | 52 | 29 | 19 | 12 |
| market_value/GK/single | 59 | 33/26 | 0.04 | 0.27 | 0.33 | 0.45 | 0.85 | 42 | 20 | 12 | 5 |
| market_value/MID/multi | 167 | 90/77 | 0.04 | 0.25 | 0.38 | 0.51 | 0.92 | 115 | 72 | 45 | 25 |
| market_value/MID/single | 132 | 84/48 | 0.03 | 0.22 | 0.35 | 0.43 | 0.89 | 88 | 42 | 21 | 7 |
### 1.3 Pool-wide retention, original vs generated

| threshold | retained | % of pool | original | generated |
|---|---|---|---|---|
| >= 0.30 | 1,937 | 67.0% | 1,087 / 1,764 (61.6%) | 850 / 1,126 (75.5%) |
| >= 0.40 | 1,277 | 44.2% | 712 / 1,764 (40.4%) | 565 / 1,126 (50.2%) |
| >= 0.50 | 765 | 26.5% | 411 / 1,764 (23.3%) | 354 / 1,126 (31.4%) |
| >= 0.55 | 594 | 20.6% | 323 / 1,764 (18.3%) | 271 / 1,126 (24.1%) |
| >= 0.60 | 427 | 14.8% | 245 / 1,764 (13.9%) | 182 / 1,126 (16.2%) |
| >= 0.70 | 200 | 6.9% | 129 / 1,764 (7.3%) | 71 / 1,126 (6.3%) |

### 1.4 The one structural problem with an absolute threshold

The score scale is **not calibrated across units.** At 0.50 retention runs from
11.5% (`market_value/DEF/single`, 15 of 130) to 44.6%
(`classification_B/MID/multi`, 54 of 121). By objective, retention at 0.50 is
classification B 35.3%, classification A 25.7%, market value 20.9%.

This is partly substantive - the model plainly regards short-horizon market
value *growth* as harder to predict from football metrics than career class, and
says so in its reasoning - and partly a scale artefact. Either way the
consequence is the same: an absolute threshold hands the hardest objective the
smallest feature set, which is the opposite of what a modelling argument would
suggest. This is the single strongest argument for a relative rule, and it is
weighed in section 3.

---

## 2. LLM-Rank

### 2.1 The decisive measurement: each method against itself

Repetition stability is the precondition for any method to carry information.
Measured as the mean Spearman correlation over all 10 repetition pairs per unit:

| | mean rho across repetitions |
|---|---|
| **LLM-Score** | **0.946** |
| **LLM-Rank** | **0.637** |
| LLM-Score aggregate vs LLM-Rank aggregate | 0.676 |

**LLM-Rank disagrees with itself (0.637) about as much as it disagrees with
LLM-Score (0.676).** A second independent ranking of the same feature list is
almost as different from the first as a completely different elicitation method
is. There is therefore very little stable signal in the full ordering for a
cross-method comparison to recover.

Rank stability degrades sharply with pool size - corr(n, rank rho) = **-0.608**,
with mean rho **0.870** for units under 80 candidates and **0.585** for units of
130 or more. Score moves the other way, corr(n, score rho) = +0.436. Ordering
150 items in one response is simply a harder task than scoring one item 150
times, and the artefacts land in the middle of the list.

| unit | n | Score rep-to-rep rho | Rank rep-to-rep rho | Score vs Rank rho | top-10 shared | top-quartile shared |
|---|---|---|---|---|---|---|
| classification_A/DEF/multi | 124 | 0.959 | 0.444 | 0.711 | 6/10 | 74% |
| classification_A/DEF/single | 116 | 0.930 | 0.401 | 0.387 | 1/10 | 38% |
| classification_A/FWD/multi | 140 | 0.951 | 0.507 | 0.609 | 7/10 | 69% |
| classification_A/FWD/single | 148 | 0.959 | 0.761 | 0.770 | 4/10 | 78% |
| classification_A/GK/multi | 92 | 0.918 | 0.620 | 0.595 | 3/10 | 57% |
| classification_A/GK/single | 38 | 0.947 | 0.932 | 0.603 | 9/10 | 90% |
| classification_A/MID/multi | 158 | 0.958 | 0.635 | 0.622 | 7/10 | 70% |
| classification_A/MID/single | 132 | 0.963 | 0.519 | 0.701 | 5/10 | 73% |
| classification_B/DEF/multi | 139 | 0.952 | 0.459 | 0.717 | 6/10 | 74% |
| classification_B/DEF/single | 144 | 0.923 | 0.570 | 0.676 | 5/10 | 75% |
| classification_B/FWD/multi | 133 | 0.971 | 0.330 | 0.721 | 7/10 | 58% |
| classification_B/FWD/single | 124 | 0.957 | 0.682 | 0.788 | 5/10 | 74% |
| classification_B/GK/multi | 94 | 0.934 | 0.743 | 0.561 | 3/10 | 67% |
| classification_B/GK/single | 71 | 0.937 | 0.793 | 0.623 | 6/10 | 89% |
| classification_B/MID/multi | 121 | 0.960 | 0.628 | 0.749 | 5/10 | 67% |
| classification_B/MID/single | 107 | 0.960 | 0.679 | 0.644 | 6/10 | 67% |
| market_value/DEF/multi | 163 | 0.938 | 0.464 | 0.698 | 6/10 | 73% |
| market_value/DEF/single | 130 | 0.924 | 0.665 | 0.620 | 6/10 | 75% |
| market_value/FWD/multi | 138 | 0.961 | 0.700 | 0.745 | 5/10 | 71% |
| market_value/FWD/single | 148 | 0.957 | 0.563 | 0.827 | 5/10 | 70% |
| market_value/GK/multi | 72 | 0.933 | 0.854 | 0.755 | 5/10 | 72% |
| market_value/GK/single | 59 | 0.913 | 0.902 | 0.750 | 5/10 | 80% |
| market_value/MID/multi | 167 | 0.952 | 0.719 | 0.727 | 5/10 | 69% |
| market_value/MID/single | 132 | 0.944 | 0.713 | 0.631 | 5/10 | 73% |
### 2.2 Where Rank *is* reliable: the very top

Restricting attention to the top 10, the picture improves markedly. Mean
overlap of the top 10 between two independent runs of the same method:

| | top-10 overlap |
|---|---|
| Rank vs Rank (own repetitions) | 7.2 / 10 |
| Score vs Score (own repetitions) | 7.6 / 10 |
| Score aggregate vs Rank aggregate | 5.3 / 10 |

Top-quartile agreement between the two aggregates averages **71%**. So the
methods broadly concur about the leading quarter of each pool, and Rank's
instability is concentrated in the middle and tail - exactly the region a
selection rule does not need.

### 2.3 Concrete agreement

`classification_A/MID/multi`, top 5 of both methods: `mv_start_eur_s1`
(score 0.800, SD 0.000, Borda rank 1), `mv_end_eur_s1` (0.800, SD 0.000, rank 2),
`tier_s1` (0.758, rank 4). Rank position SD across the five repetitions is 0.4,
0.4 and 1.8 - near unanimous in both methods.

`classification_B/GK/multi`: `gk_prevented_goals_mean_observed`, a MALMAS
feature, score 0.804 and Borda rank 4 with rank position SD **exactly 0.0** -
placed identically in all five rankings.

`market_value/FWD/single`: `mv_end_log_tier_zscore`, generated, score 0.716,
Borda rank 4, position SD 0.8.

### 2.4 Concrete disagreement - and whether it is information or noise

Only **49 of 2,890** candidates (1.7%) show both a large cross-method gap
(>30 percentile points) and a reproducible rank placement (position SD under 6%
of pool size). Across the whole pool, corr(|percentile gap|, relative rank
position SD) is only **0.150** - so the disagreement is *not* purely rank noise,
but it is rare.

**Rank is right and Score is wrong (systematically):**

| unit | feature | score | Borda rank | in top-10 of |
|---|---|---|---|---|
| classification_B/GK/multi | `Conceded goals per 90_s1` | 0.350 (#72/94) | **5** | 5/5 |
| classification_B/GK/multi | `xG against per 90_s1` | 0.350 (#72/94) | **6** | 5/5 |
| classification_A/GK/single | `age` | 0.460 | **6** | 5/5 |
| classification_B/MID/single | `age` | 0.470 | **3** | 4/5 |
| market_value/GK/single | `mv_season_start_eur` | 0.488 | **2** | 5/5 |
| market_value/MID/single | `age_distance_from_peak` | 0.254 (#93/132) | **4** | 5/5 |

Two coherent Score blind spots appear here. First, **age**: scored 0.36-0.47
across several units and consequently just below any sensible cut, yet placed
top-10 unanimously by Rank. Age is the canonical predictor of a career
trajectory and of valuation growth; judging it in isolation, the model calls it
"demographic context", while judging it against the alternatives it recognises
its dominance. Second, **goalkeeper goals-against metrics**, discounted in
isolation as team-dependent but ranked 5th and 6th of 94 in every repetition.

**Score is right and Rank is wrong (also systematically):**

`classification_A/DEF/single` is the clearest case, and the most instructive
failure in the whole run. The five rankings are **bimodal**:

```
rep1 top: mv_end_eur | mv_start_eur | club_tier | tier | minutes | matches
rep2 top: xA per 90  | Assists per 90 | xG per 90 | Goals per 90 | ...
rep3 top: mv_start_eur | mv_end_eur | minutes | age | club_tier | tier
rep4 top: xA per 90  | Assists per 90 | xG per 90 | Goals per 90 | ...
rep5 top: xG per 90  | xA per 90 | Assists per 90 | Goals per 90 | ...
SCORE  : mv_end_eur 0.78 | mv_start_eur 0.78 | club_tier 0.72 | tier 0.62 | ...
```

The model is flipping between two whole interpretive frames - "what makes a
defender reach an elite career tier" vs "what are the strongest attacking output
metrics" - and Borda then averages two incompatible readings into a ranking that
represents neither, putting `xA per 90` first for *defenders*. LLM-Score shows no
such flipping anywhere: its rep-to-rep rho on this same unit is 0.930.

This is why **Rank must never be allowed to remove a feature.** A consensus rule
(score >= 0.50 AND Borda top half) drops 80 of the 765 score-qualified features,
and its ten highest-scoring casualties all have enormous rank position SD -
`recent_minutes_vs_history_ratio` (score 0.686, Borda 90/167, position SD
**58.3**), `matches_s1` (0.684, 88/167, SD 41.0), `prog_passes_vs_peer_level_median`
(0.660, 97/132, SD 42.6). Rank is not rejecting these; it cannot place them at
all, and a consensus rule reads its inability as a verdict.

### 2.5 Verdict on LLM-Rank

Rank does not add enough stable information to act as a primary or veto
criterion: its own repetitions agree at rho 0.637, and used as a filter it would
reproducibly remove only 9 of the 765 score-qualified features. It does add
information in **one narrow, measurable direction** - promoting features whose
value is only visible in comparison with the alternatives, which single-feature
scoring systematically under-rates. That contribution is real, it is
professionally coherent (age, GK goals-against, valuation level), and it can be
isolated by requiring the promotion to reproduce across independent rankings.

---

## 3. Candidate selection rules

### 3.1 The five rules compared

- **A - Score >= 0.50.** The midpoint of the scale the model was explicitly
  anchored on ("Use 0.0 for a feature of no use and 1.0 for a feature of the
  highest possible use"). `threshold` is a parameter of the official LLM-Select
  implementation, so this is within the original methodology, not an extension.
- **B - Score >= 0.40.**
- **C - Score >= 0.50 OR placed in the top 10 of at least 4 of the 5 independent
  rankings.** Score decides; Rank may only promote, and only reproducibly.
- **D - Score >= 0.50 AND Borda rank in the top half.** Cross-method consensus.
- **E - Top 30% by score within each unit.** Relative, equalises proportions.

| unit | candidates | A score>=0.50 | B score>=0.40 | C **A or top-10 in >=4/5** | D A and Borda top half | E top 30% by score |
|---|---|---|---|---|---|---|
| classification_A/DEF/multi | 124 (90/34) | 31 (16/15) | 48 (30/18) | **31 (16/15)** | 28 (15/13) | 39 (23/16) |
| classification_A/DEF/single | 116 (84/32) | 15 (11/4) | 40 (26/14) | **15 (11/4)** | 14 (11/3) | 35 (23/12) |
| classification_A/FWD/multi | 140 (87/53) | 36 (24/12) | 53 (31/22) | **36 (24/12)** | 32 (23/9) | 42 (28/14) |
| classification_A/FWD/single | 148 (81/67) | 38 (15/23) | 64 (30/34) | **38 (15/23)** | 36 (15/21) | 46 (20/26) |
| classification_A/GK/multi | 92 (39/53) | 29 (13/16) | 45 (18/27) | **31 (15/16)** | 24 (10/14) | 28 (12/16) |
| classification_A/GK/single | 38 (33/5) | 10 (9/1) | 21 (18/3) | **11 (10/1)** | 9 (8/1) | 12 (11/1) |
| classification_A/MID/multi | 158 (90/68) | 45 (29/16) | 77 (48/29) | **45 (29/16)** | 40 (28/12) | 48 (30/18) |
| classification_A/MID/single | 132 (84/48) | 37 (23/14) | 68 (45/23) | **37 (23/14)** | 32 (21/11) | 40 (24/16) |
| classification_B/DEF/multi | 139 (90/49) | 35 (18/17) | 65 (33/32) | **35 (18/17)** | 31 (16/15) | 43 (24/19) |
| classification_B/DEF/single | 144 (84/60) | 32 (18/14) | 61 (35/26) | **33 (18/15)** | 29 (16/13) | 44 (24/20) |
| classification_B/FWD/multi | 133 (87/46) | 57 (28/29) | 77 (39/38) | **57 (28/29)** | 49 (24/25) | 40 (19/21) |
| classification_B/FWD/single | 124 (81/43) | 45 (24/21) | 63 (37/26) | **45 (24/21)** | 40 (21/19) | 42 (22/20) |
| classification_B/GK/multi | 94 (39/55) | 38 (12/26) | 61 (23/38) | **40 (14/26)** | 33 (11/22) | 29 (11/18) |
| classification_B/GK/single | 71 (33/38) | 22 (12/10) | 38 (22/16) | **22 (12/10)** | 19 (10/9) | 22 (12/10) |
| classification_B/MID/multi | 121 (90/31) | 54 (30/24) | 77 (50/27) | **54 (30/24)** | 47 (25/22) | 37 (22/15) |
| classification_B/MID/single | 107 (84/23) | 41 (33/8) | 64 (53/11) | **43 (34/9)** | 32 (26/6) | 34 (28/6) |
| market_value/DEF/multi | 163 (90/73) | 25 (9/16) | 45 (15/30) | **25 (9/16)** | 23 (9/14) | 49 (18/31) |
| market_value/DEF/single | 130 (84/46) | 15 (8/7) | 29 (16/13) | **18 (8/10)** | 15 (8/7) | 41 (23/18) |
| market_value/FWD/multi | 138 (87/51) | 38 (19/19) | 64 (32/32) | **38 (19/19)** | 33 (18/15) | 42 (21/21) |
| market_value/FWD/single | 148 (81/67) | 25 (12/13) | 54 (27/27) | **26 (12/14)** | 25 (12/13) | 45 (23/22) |
| market_value/GK/multi | 72 (39/33) | 19 (9/10) | 29 (14/15) | **20 (9/11)** | 19 (9/10) | 23 (10/13) |
| market_value/GK/single | 59 (33/26) | 12 (8/4) | 20 (11/9) | **16 (9/7)** | 12 (8/4) | 18 (10/8) |
| market_value/MID/multi | 167 (90/77) | 45 (17/28) | 72 (31/41) | **45 (17/28)** | 42 (15/27) | 51 (20/31) |
| market_value/MID/single | 132 (84/48) | 21 (14/7) | 42 (28/14) | **23 (14/9)** | 21 (14/7) | 41 (28/13) |
| **TOTAL** | **2890 (1764/1126)** | **765 (411/354)** | **1277 (712/565)** | **784 (418/366)** | **685 (373/312)** | **891 (486/405)** |
### 3.2 Advantages and limitations

**A - Score >= 0.50.** *For:* one number, semantically anchored at the midpoint
of a scale whose endpoints were given in the prompt; highly reproducible
(Jaccard **0.918** between the 5-repetition selection and all ten 3-repetition
subsets); uses only the method that demonstrably works. *Against:* retention
varies 11.5%-44.6% across units because the scale is not calibrated across
tasks, so market value systematically receives the fewest features; and it
carries the Score blind spots documented in 2.4 - `age` is excluded from four
units, `mv_season_start_eur` from `market_value/GK/single` at 0.488.

**B - Score >= 0.40.** *For:* retains 1,277, protecting against any single
borderline exclusion. *Against:* 0.40 has no semantic anchor, and the sample-size
consequence is real - in the smallest classification units it leaves **5.2
observations per feature** (`classification_B/GK/multi`: 319 rows, 61 features),
which is too thin for a 3-class target. It defers the selection problem to the
model rather than solving it.

**C - A, plus a reproducible Rank promotion.** *For:* keeps everything A keeps,
and repairs A's one measured, systematic defect using the only part of LLM-Rank
that is reliable (top-10, 7.2/10 self-overlap); the >=4/5 requirement is what
makes it safe - it admits the unanimous GK and age promotions while excluding
every one of the six `classification_A/DEF/single` attacking metrics, which reach
the top 10 in only 3 of 5 repetitions. Uses both methods without letting the
unstable one subtract. Adds only **19 features in total, across 10 of 24 units**,
so it cannot bloat the pool. *Against:* two criteria instead of one; "top 10" and
"4 of 5" are two chosen constants, each justified by a measurement (2.2 and 2.4)
rather than derived; it does nothing about the cross-unit calibration problem.

**D - Consensus.** *For:* intuitively appealing, both methods must agree.
*Against:* **disqualified by the evidence.** It removes 80 features whose only
offence is that Rank could not place them consistently (position SDs of 41-58
positions); it treats rank noise as a negative verdict. Section 2.4.

**E - Top 30% within unit.** *For:* equal proportional retention; immune to the
cross-unit calibration problem. *Against:* it prescribes a feature count - 30% is
arbitrary and nothing in the results points to it; it ignores the score's actual
value, so a unit whose best feature scores 0.78 and one whose best scores 0.92
both surrender exactly 70%; and it is the least reproducible of the rules
considered because it depends on rank order near the cut rather than on an
absolute level.

### 3.3 Recommendation: Rule C

**Retain a candidate if its mean LLM-Score over the five repetitions is at least
0.50, or if it appears in the top 10 of at least four of the five independent
LLM-Rank repetitions.**

| unit | rows | candidates | selected | original | generated | rescued by Rank | obs per feature |
|---|---|---|---|---|---|---|---|
| classification_A/DEF/multi | 1,981 | 124 | 31 | 16 | 15 | 0 | 64 |
| classification_A/DEF/single | 653 | 116 | 15 | 11 | 4 | 0 | 44 |
| classification_A/FWD/multi | 1,227 | 140 | 36 | 24 | 12 | 0 | 34 |
| classification_A/FWD/single | 398 | 148 | 38 | 15 | 23 | 0 | 10 |
| classification_A/GK/multi | 330 | 92 | 31 | 15 | 16 | 2 | 11 |
| classification_A/GK/single | 110 | 38 | 11 | 10 | 1 | 1 | 10 |
| classification_A/MID/multi | 1,604 | 158 | 45 | 29 | 16 | 0 | 36 |
| classification_A/MID/single | 553 | 132 | 37 | 23 | 14 | 0 | 15 |
| classification_B/DEF/multi | 1,880 | 139 | 35 | 18 | 17 | 0 | 54 |
| classification_B/DEF/single | 1,154 | 144 | 33 | 18 | 15 | 1 | 35 |
| classification_B/FWD/multi | 1,172 | 133 | 57 | 28 | 29 | 0 | 21 |
| classification_B/FWD/single | 733 | 124 | 45 | 24 | 21 | 0 | 16 |
| classification_B/GK/multi | 319 | 94 | 40 | 14 | 26 | 2 | 8 |
| classification_B/GK/single | 211 | 71 | 22 | 12 | 10 | 0 | 10 |
| classification_B/MID/multi | 1,480 | 121 | 54 | 30 | 24 | 0 | 27 |
| classification_B/MID/single | 938 | 107 | 43 | 34 | 9 | 2 | 22 |
| market_value/DEF/multi | 61,241 | 163 | 25 | 9 | 16 | 0 | 2450 |
| market_value/DEF/single | 16,420 | 130 | 18 | 8 | 10 | 3 | 912 |
| market_value/FWD/multi | 40,442 | 138 | 38 | 19 | 19 | 0 | 1064 |
| market_value/FWD/single | 12,249 | 148 | 26 | 12 | 14 | 1 | 471 |
| market_value/GK/multi | 12,264 | 72 | 20 | 9 | 11 | 1 | 613 |
| market_value/GK/single | 3,993 | 59 | 16 | 9 | 7 | 4 | 250 |
| market_value/MID/multi | 49,067 | 167 | 45 | 17 | 28 | 0 | 1090 |
| market_value/MID/single | 13,815 | 132 | 23 | 14 | 9 | 2 | 601 |
| **TOTAL** | | **2,890** | **784** | **418** | **366** | **19** | |
**784 of 2,890 (27.1%): 418 original (23.7% of 1,764) and 366 generated (32.5%
of 1,126).** Per unit: minimum 11, median 34, maximum 57.

Why this rule is defensible:

1. **No feature count is prescribed.** Each unit keeps whatever clears an
   absolute standard, from 11 to 57.
2. **The threshold is anchored, not chosen for its output.** 0.50 is the
   midpoint of the scale defined in the prompt, and `threshold` is a parameter of
   the published LLM-Select implementation.
3. **It rests on the method that is actually reproducible** - Score, rho 0.946
   across repetitions, Jaccard 0.918 under 3-of-5 resampling (Borda top-30% by
   comparison: 0.824).
4. **It uses LLM-Rank only where Rank was measured to be reliable**, and only to
   add, never to remove.
5. **It is independent of the classical arm** and of any downstream model fit.
6. **Sample size stays sound:** 8.0 to 64 observations per selected feature in
   the classification units, 250 to 2,450 in market value. Rule B would drop the
   worst case to 5.2.

Honest limitations to record in the write-up:

- **Cross-unit calibration is not solved.** Market value retains 20.9% and
  classification B 35.3%. If that asymmetry is judged unacceptable, the fix is a
  per-objective threshold, which costs the single-number simplicity.
- **`classification_A/DEF/single` keeps only 15 of 116 (12.9%)**, the tightest
  unit, and Rule C rescues nothing there because its rankings were the bimodal
  ones. 653 rows over 15 features is statistically comfortable, but this unit is
  the one to watch downstream.
- **The LLM cannot see missingness.** Five selected features exceed 50% missing,
  all career-peak transfer-fee features in market-value multi units
  (`valuation_to_career_peak_ratio_s1` 74.8% missing, score 0.500;
  `career_peak_fee_to_current_mv_log` 71.6%, score 0.596). They were judged on
  their description alone. 20 selected features exceed 20% missing. Whether to
  add a missingness guard is a separate decision, deliberately not folded into
  this rule.
- **Scores cluster on round values** (0.4, 0.45, 0.5), so the cut is not
  razor-sharp: between 3 and 11 features per unit sit within 0.04 below the line.
- Haiku only, five repetitions, one description per feature. No
  description-quality ablation was run.

### 3.4 Not implemented

No selection has been applied and no file has been written to the candidate
datasets. On approval, the rule is applied from `LLM_SELECT_RESULTS.csv` plus the
per-repetition ranking files, writing a `selected.csv` per unit alongside the
existing `candidates.csv`.

---

**Follow-up (2026-12-23).** Rule C below was judged too restrictive. A sensitivity
analysis over Score thresholds {0.30 … 0.50} and Rank promotion {top-10, top-15} x
{>=3/5, >=4/5} is recorded in `LLM_SELECT_SENSITIVITY_ANALYSIS.md`, which
supersedes section 3's recommendation only — every result in this document stands.
The revised recommendation is **score >= 0.40 OR top-15 in >=4 of 5 repetitions**
(1,292 features, 44.7%).
