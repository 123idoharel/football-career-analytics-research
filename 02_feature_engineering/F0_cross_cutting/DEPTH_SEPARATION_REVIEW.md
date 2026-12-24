# Single-season and multi-season representations for market value and destination performance

**Revision 2 — the recommendation has changed.** Revision 1 recommended against separation. On the
reframing that the criterion is the **final engineered representation** rather than the completeness of
the raw MALMAS input, **I now recommend the separation, for both objectives, with four conditions**
(§9). §2 states exactly which of revision 1's arguments do not survive that reframing, which do, and
which of them was simply wrong.

**Status: submitted for approval. Nothing is approved and nothing is implemented.** The approved
methodology (`FEATURE_ENGINEERING_REVIEW.md`, revision 9) is **unmodified**; §10 is the diff the
recommendation implies. No model was trained and no paid API call was made. Every figure was measured on
the authoritative shared population of §2.6.1 (**427,558 eligible player-seasons / 111,935 players**);
scripts are in `measurement/depth_separation/`.

---

## 1. Recommendation

| objective | recommendation | strength of the case |
|---|---|---|
| **Market value** | **Separate.** Two representations per position — single-season and a shared 2–5-season — each **shared across +1y, +2y and +3y** | strong; the two settings are *current status* versus *status plus development*, and the measured residual regime difference grows with the horizon |
| **Destination performance** | **Separate.** Two representations per position, each shared across that group's approved targets | strong on information structure, **qualified on GK**: the GK single-season cell is 1,541 arrivals / 1,464 players (≈308 test arrivals for 6 targets) |
| **Classification** | unchanged — it already separates | — |

**Result: 32 representation cells · 32 MALMAS runs · 32 LLM-Select · 64 statistical selections · 96
final representations**, and all three objectives then share one architecture: **two information
settings × four positions × three methodologies**.

The decisive measured facts, each developed below:

| # | finding | where |
|---|---|---|
| 1 | In this project's own precedent, **22.0–30.0%** of a multi-season final vector is history-only. Under a unified cell that block is structurally undefined for the **21–24%** of rows at depth 1 — about **5–7% of all cells of the delivered matrix**, concentrated entirely in one quarter of the rows | §5.1 |
| 2 | **Depth-adaptive history features are computable for essentially the whole 2–5 stratum** — 99.93–99.95% on well-covered metrics, 100% structurally. The multi-season vector therefore need not carry structural missingness at all, which is what revision 1 got wrong | §5.2 |
| 3 | **Every depth-1 cell is large enough for feature engineering** — 2,934–18,005 observations for market value, 1,541–8,589 arrivals for destination, all above the classification RS1 populations already accepted (2,101 / 3,755). One cell, destination GK, is thin for *evaluation* | §5.3 |
| 4 | Under a unified cell the selection budget is allocated by comparing screening statistics computed on **different subpopulations** — 100% / 79% / 34% of the rows. Separation makes every candidate within a cell comparable on the same rows | §6.3 |
| 5 | The eight added MALMAS runs are the **cheapest** in the set: a single-season schema measures **0.43×** a multi-season one. "+33% of cells" is not +33% of generation cost | §7 |

**What is not a reason, and I want to be explicit about it:** separation adds **no** information to any
observation, and it does not enlarge the single-season feature space — every feature computable from one
season is already computable, and already scored, on every row of a unified cell. The case rests
entirely on the *shape of the delivered vector*, on *where selection statistics are computed*, and on
*architectural coherence*. That is a legitimate basis, and it is the basis the brief names.

---

## 2. What changed from revision 1, and what did not

| revision 1 argument | status now |
|---|---|
| "The separation adds no information to any observation" | **True, and conceded as not decisive.** The deliverable of this research stage is a representation, not an information set. A vector in which a quarter of the columns are undefined for a quarter of the rows is a worse artifact than two vectors in which none are, even when the information content is identical |
| "Depth 1 is panel visibility, not a career stage — 38.7–47.8% are aged ≥24, 24–30% sit in season 2015" | **True, and correctly reclassified.** This constrains what cross-setting results may be *claimed*, not how the representation should be built. It becomes condition 3 of §9, not an objection |
| "Most of the target difference is composition — the market-value gap falls from 0.234 to 0.079 log points within age × tier, the destination gap from 0.177 to 0.121 sd" | **True, and relevant downstream, not here.** It bounds how much a *model* gains from separate fitting. It says nothing about whether the representation should contain undefined columns |
| "Separation does not remove the raggedness it targets — a five-slot feature is still undefined for 58–68% of the 2–5 stratum" | **This was wrong.** It measured *fixed five-slot expressions on raw inputs*. Written adaptively, a 2–5 history feature is computable for **99.93–99.95%** of that stratum (§5.2). The correct statement is that adaptive forms solve the 2–5 raggedness and separation solves the depth-1 block: they are **complements, not substitutes** |
| "The strata overlap in players — 55–56% (market value), 25% (destination)" | **True, and retained** as a constraint on evaluation and on cross-setting interpretation (§6.4, §9) |
| "Graded depth carries about twice the information of the binary split" | **True but misapplied.** Under separation the 2–5 cell still carries `n_obs_seasons`, so the graded signal is retained *and* the binary partition is added. Separation does not discard it |

Two revision-1 points stand as **costs of the recommendation**, not as objections to it: the controlled
history-restriction experiment of §6.4 loses its depth-1 arm (§6.4 here), and the two operational
generations that solved this problem at scale both chose unified vectors (§8).

---

## 3. The two architectures, concretely

### 3.1 Market value

| | **unified (approved)** | **separated (proposed)** |
|---|---|---|
| **Raw dataset per position** | one table over all depths: the five-slot structure of §6.3 — *M* metrics × 5 slots + *M*×5 availability flags + 12 structural + context/economics. DEF 722 raw columns. Depth-1 rows carry `s2..s5` empty | **two** tables. **RS1:** *M* metric columns + *M* availability flags + context/economics, no slot, gap or depth block — DEF 142 columns, **no structural NaN anywhere**. **2–5:** the same 722-column five-slot structure, on the 78–76% of rows that have history |
| **Feature engineering** | one MALMAS run, one LLM-Select pass, one statistical selection, one budget, per position; candidates range over level and history families together | two runs, two LLM-Select passes, two statistical selections, two budgets, per position; the RS1 run can only author snapshot features, the 2–5 run authors snapshot **and** development features |
| **Final vector, depth-1 row** | level, peer-standing, context, economic and opportunity features **populated**; development, consistency and trajectory features **structurally NaN** — 22.0–30.0% of the vector by the precedent of §5.1 | a vector of snapshot features only, **fully populated**, selected on and for this population |
| **Final vector, depth 2–5 row** | fully populated if history features are written adaptively; 58–68% NaN in the development block if they are written as fixed five-slot expressions | identical — adaptive forms remain mandatory (§9, condition 1) |
| **Shared across horizons** | yes | **yes, within each setting** — as the brief requires |

### 3.2 Destination performance

The information split is cleaner here, and one measurement makes that concrete. **Previous transitions**,
a history family the brief names explicitly, are present for **66.1%** of depth-2–5 arrivals and for
**5.2%** of depth-1 arrivals — and those 5.2% exist only because a player can arrive twice inside one
season or via a non-adjacent move. The family is essentially *defined* by the partition.

| | **unified (approved)** | **separated (proposed)** |
|---|---|---|
| **Final vector, depth-1 arrival** | current professional profile, source club and league characteristics, destination context, economics — **populated**; development, consistency, previous transitions, competitive-environment trajectory — **NaN** | current profile, source and destination context, economics; **no undefined columns** |
| **Final vector, depth 2–5 arrival** | the same plus development, consistency, previous transitions and trajectory, adaptive over available seasons | identical |
| **Shared across targets** | one representation per position across that group's targets | **one per position *and setting*** across that group's targets — as the brief requires |

### 3.3 What the raw input still looks like, and why that is now beside the point

In the 2–5 table the raw input is **still ragged** — depth-2 rows have three empty slots. That is
correct and should not be "fixed": §8's three kinds of missing must remain distinguishable, and
`obs_s{k}` and `avail_{metric}_s{k}` stay separate flags. The proposal does not clean the input; it
changes which **final** features are built from it, and for which rows. Genuine missingness —
a metric that was never measured, a valuation that does not exist — remains visible in both
architectures and must never be confused with depth (§5.2 quantifies both).

---

## 4. Measured populations (condensed from revision 1)

Depth = qualifying seasons (≥450 minutes, 131 competitions) at or before the anchor or source season,
capped at five — the count that governs what can fill a slot.

| objective | observations | players | depth-1 obs | share | depth-1 players | players in both strata |
|---|---:|---:|---:|---:|---:|---:|
| Market value +1y | 239,942 | 66,610 | 50,442 | **21.02%** | 50,442 | 56.11% |
| Market value +2y | 190,184 | 56,179 | 42,204 | **22.19%** | 42,204 | 56.07% |
| Market value +3y | 148,953 | 47,866 | 35,872 | **24.08%** | 35,872 | 55.21% |
| Destination | 105,854 | 49,468 | 22,344 | **21.11%** | 21,182 | 25.27% |

Observations by individual depth:

| | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| MV +1y | 50,442 | 42,948 | 36,611 | 30,808 | 79,133 |
| MV +2y | 42,204 | 36,043 | 30,834 | 25,253 | 55,850 |
| MV +3y | 35,872 | 30,510 | 25,483 | 20,387 | 36,701 |
| Destination | 22,344 | 21,180 | 17,225 | 13,582 | 31,523 |

Per position, depth 1 against depth 2–5 (observations; destination also distinct players):

| cell | GK | DEF | MID | FWD / ATT |
|---|---:|---:|---:|---:|
| MV +1y depth 1 | 4,115 | 18,005 | 15,144 | 13,178 |
| MV +2y depth 1 | 3,461 | 14,983 | 12,603 | 11,157 |
| MV +3y depth 1 | **2,934** | 12,683 | 10,778 | 9,477 |
| Destination depth 1 | **1,541** (1,464 players) | 8,101 (7,662) | 4,113 (3,941) | 8,589 (8,115) |
| MV +1y depth 2–5 | 13,938 | 71,546 | 57,134 | 46,882 |
| Destination depth 2–5 | 4,809 | 31,163 | 16,754 | 30,784 |

Composition of the depth-1 stratum, retained from revision 1 because it governs **interpretation**:
median age 22 (market value) and 23 (destination) against 27 and 26; **38.7–47.8% aged ≥24**;
**24.3–29.5%** in season 2015, where the observation window opens, at median age 25–26. Season
total-variation distance between the strata 0.31–0.37, tier 0.08–0.13, position 0.02–0.03.

---

## 5. The final vector — what is measured

### 5.1 How much of a final vector is history-only

Measured on this project's own preliminary modelling datasets, which already separate RS1 from the
multi-season settings (`data/pre_model_raw/`, 16 materialised files, `FEATURE_MANIFEST.csv`):

| position | RS1 model features | multi-season model features | history-only | **history share** |
|---|---:|---:|---:|---:|
| GK | 21 | 30 | 9 | **30.0%** |
| DEF | 30 | 40 | 10 | **25.0%** |
| MID | 32 | 41 | 9 | **22.0%** |
| FWD | 30 | 39 | 9 | **23.1%** |

The DEF history-only features, by the manifest's own grouping: five professional trends
(`trend_xa`, `trend_progressive_passes`, `trend_padj_interceptions`,
`trend_defensive_duels_won_pct`, `trend_aerial_won_pct`), two economic development features
(`mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`), a role trend
(`minutes_share_trend_horizon`), a tier-direction feature (`tier_direction_horizon`) and a consistency
feature (`weakest_season_minutes_share_horizon`). **The RS1 feature set is a strict subset: 0 columns
exist in RS1 and not in the multi-season set.**

Two consequences, both measured rather than argued:

- **Under a unified architecture**, a depth-1 observation receives a final vector with **22.0–30.0% of
  its columns structurally undefined** — and multiplying by the depth-1 share, **5.0–6.8% of all cells
  in the delivered matrix** are structurally undefined, every one of them inside the quarter of rows
  that has no history. (DEF market value +1y: 20.1% × 25.0% = 5.0%; GK: 22.8% × 30.0% = 6.8%.)
- **Under separation**, that figure is **0%** in the RS1 vector by construction, and in the 2–5 vector it
  is the residual of §5.2 — under 0.1% for well-covered metrics.

**Caveat, stated plainly:** the preliminary vectors were built on the small 12/21/23/21 pools, by one
methodology, for classification. The research vectors will be built from a far larger base
(222/722/722/692 raw columns) by three methodologies, and the history share of *those* vectors is not
knowable until generation and selection have run. 22–30% is the best available anchor, not a prediction.

### 5.2 Can meaningful multi-season features be computed consistently across depths 2–5?

**Yes — measured.** A depth-adaptive feature (a NaN-aware reduction over *available* slots, declared
`min_slots_required = 2`) is computable for:

| computable for | MV +1y | MV +2y | MV +3y | Destination |
|---|---:|---:|---:|---:|
| **structurally (≥2 observed seasons)**, within depth 2–5 | **100%** | **100%** | **100%** | **100%** |
| ≥2 defined values of `Passes per 90` | 99.95% | 99.95% | 99.94% | 99.93% |
| ≥2 defined values of `Accurate passes, %` | 99.95% | 99.95% | 99.94% | 99.93% |
| ≥2 defined values of `Duels per 90` | 99.95% | 99.95% | 99.94% | 99.93% |
| ≥2 defined values of `Average long pass length, m` | 99.82% | 99.81% | 99.80% | 99.78% |
| ≥2 defined values of `Accurate smart passes, %` | 87.43% | 88.34% | 88.79% | 88.42% |
| ≥2 defined values of `Penalty conversion, %` | **13.79%** | **13.45%** | **12.88%** | **15.17%** |
| ≥2 valuations (economic history) | 95.02% | 94.29% | 93.52% | **84.09%** |
| ≥1 valuation at all | 100% | 100% | 100% | 93.00% |
| **a fixed five-slot expression** | 41.76% | 37.74% | 32.46% | 37.75% |

Read the last row against the first. **Structural depth is not the binding constraint on a multi-season
feature — the way the feature is written is.** Adaptive: ~100%. Fixed five-slot: about a third. And
once adaptive, the remaining gaps are **genuine, not structural**: `Penalty conversion, %` is undefined
for 85–87% of the stratum because most players take no penalties (§7.4's undefined case), and economic
history is missing for 5.0% (market value) to 15.9% (destination) because no prior valuation exists.
Those gaps are identical under both architectures, carry availability indicators under §8, and must stay
distinguishable from depth — which is exactly the brief's requirement.

Two history families the brief names are **structurally complete** at depth 2–5: competitive-context
trajectories, because tier is a time-invariant property of the competition (§2.1), so a tier path is
defined whenever two seasons are observed; and previous transitions for destination, at 66.1%, where the
missing third is a genuine fact (the player has only one observed arrival), not a structural gap.

### 5.3 Are the single-season populations sufficient?

**For feature engineering: yes, in all eight cells.** The smallest are destination GK at 1,541 arrivals
over 1,464 players and market value +3y GK at 2,934 anchors. Both exceed §8's screening minimum of 500
rows per statistic by a wide margin, and both exceed the classification RS1 populations the approved
architecture already treats as sufficient (Version A 2,101 players, Version B 3,755).

**For independent predictive evaluation: yes, except destination GK.** Expected test sides at the
approved 80/20 player split:

| cell | depth-1 test observations | targets it must support |
|---|---:|---|
| MV +1y DEF / MID / FWD / GK | 3,601 / 3,029 / 2,636 / 823 | one target, three horizons |
| MV +3y GK | 587 | one target |
| Destination DEF / ATT / MID | 1,620 / 1,718 / 823 | 10 targets each |
| **Destination GK** | **308** | **6 targets** |

308 test arrivals carrying a three-way methodology comparison across six targets is thin — not unusable,
but it will not settle a close comparison, and §14.6 should say so in advance rather than after.

### 5.4 Cost, measured

The eight added cells are single-season cells, and a single-season MALMAS schema is **0.43×** the size
of a multi-season one, rendered by the same method as §7.13:

| position | multi-season schema | single-season schema | ratio |
|---|---:|---:|---:|
| GK | 13,801 chars (~3,833 tokens) | 5,953 (~1,653) | 0.43× |
| DEF | 46,630 (~12,952) | 20,166 (~5,601) | 0.43× |
| MID | 46,625 (~12,951) | 20,165 (~5,601) | 0.43× |
| FWD | 44,626 (~12,396) | 19,258 (~5,349) | 0.43× |

So **+8 cells is roughly +3.4 run-equivalents of prompt volume**, not +8 — and every added run is also
comfortably further from the 100K-token price step of §15.5.

---

## 6. The three methodologies under each architecture

The brief asks whether separation would let each method do better. Each claim below is marked
**measured** or **expected** — the second kind requires the predictive evaluation this stage defers.

### 6.1 Classical feature engineering

**Measured:** the §11 families split cleanly by setting. Level, peer standing, context, economic,
opportunity and availability are computable from one season; Development and Consistency are not. In a
separated architecture the RS1 family list is §11 minus two families, and the 2–5 list is all eight with
the two history families written adaptively.

**Expected:** a dedicated RS1 cell lets the classical arm spend its whole budget on within-season
structure — peer standing at finer granularity, workload and opportunity interactions, league-context
detail — instead of reserving budget for families that will be void for those rows. This is plausible
and standard practice, and it cannot be verified before the representations exist.

### 6.2 MALMAS

**Measured:** a fixed five-slot candidate is informative on 33.0% of a unified market-value +1y cell and
41.8% of a 2–5 cell; an adaptive candidate on ~100% of either. MALMAS's internal gain is computed over
the whole cell, so in a unified cell a candidate that is excellent for the 79% with history is scored
across rows where it is NaN for a fifth of them — the dilution is real but modest, and **the adaptive
form removes it more completely than separation does**.

**Expected, and this is the genuine MALMAS argument for separation:** the generator's search is steered
by a schema. In an RS1 cell the schema contains no slot axis at all, so the generator cannot spend
candidates on history and must find structure inside one season. In a 2–5 cell every candidate it
proposes applies to every row. Neither is an information gain; both are a *search-allocation* gain, and
whether it materialises is exactly pilot question 6 (§9).

**Measured, and important:** MALMAS **can** express depth-adaptive candidates today. Adaptation 1
removes `fillna(0)` so an unobserved slot stays NaN; adaptation 2 enforces `min_slots_required` at
materialisation; the internal scorer passes NaN to sparsity-aware splitting. What is missing is the
obligation and the audit, not the capability (§10).

### 6.3 LLM-Select and statistical selection

**Measured, and the strongest single argument for separation.** §12.1 runs statistical selection **once
per cell on the whole development population**, §8 computes screening statistics **pairwise-complete**,
and §10.6 imposes **one fixed budget per cell**. In a unified DEF market-value cell those three rules
combine so that candidates are ranked against each other on statistics computed over different row sets:

| candidate kind | rows its screening statistic is computed on (DEF, MV +1y) |
|---|---:|
| level / context / economic (`min_slots` 1) | 89,551 (100%) |
| adaptive development (`min_slots` 2) | 71,546 (79.9%) |
| fixed five-slot (`min_slots` 5) | 30,831 (34.4%) |

Mutual information and ANOVA F estimated on 31k rows are not on the same footing as the same statistics
on 90k rows — small-sample MI in particular is biased upward — so the budget is allocated partly by
sample size. Under separation the RS1 cell screens every candidate on 18,005 rows and the 2–5 cell
screens every adaptive candidate on 71,546; the comparison inside each cell is like-for-like. Note that
mandating adaptive forms narrows this spread to 100% vs 79.9% **without** separation, so separation
closes the last fifth of it rather than all of it.

For **LLM-Select** the argument is cleaner and is about description semantics: §10.1 makes meaningful
descriptions a hard requirement, and a single description per feature cannot say "this quantity exists
for four fifths of the rows you are selecting for". In an RS1 cell every description is true of every
row. **Expected**, not measured.

### 6.4 What separation costs the design

**Measured against the approved document.** §6.4 specifies a *controlled history restriction* for market
value and destination: fix the cutoff, the target and the observation set, **use the same trained
model**, and progressively restrict available history while recomputing every history-dependent feature.
Under separation this curve can run over depths **2–5 only**: restricting an observation to one season
moves it into a different representation with a different feature set, so the depth-1 point would be a
different model and the comparison would mix model with representation. The separation therefore
**imports Version A's documented limitation** — "depth 1 uses a different representation and is reported
separately" (§6.4) — into market value and destination. This is a real loss of an approved experiment's
most informative point, and it should be accepted explicitly rather than discovered during execution.

Second cost: with two settings per objective-position, a methodology verdict becomes a blend of two
numbers, and a reversal in one setting can be masked by the other. Condition 2 of §9 addresses this.

---

## 7. Population and downstream implications, per objective

### 7.1 Market value

Each setting keeps **one representation per position shared across +1y, +2y and +3y**, so the
horizon-sharing commitment of §4.6 is preserved exactly. Populations are independent per horizon
already, so the separation simply partitions each horizon's population by setting.

- **Separate models**: yes — a representation with a different column space implies at least one
  additional trained model per cell, per methodology, per downstream family, for each horizon. That cost
  lands in the deferred stage.
- **The RS1 cell is a pure cross-section**: each player contributes exactly one depth-1 anchor
  (measured: depth-1 observations = depth-1 players, at every horizon), while the 2–5 cell averages 3.5
  rows per player. The two cells are structurally different estimation problems; a direct comparison of
  their accuracies measures that difference as much as anything else.
- **The depth-1 target is noisier**: log-growth sd 0.630 against 0.511 (+1y), 0.876 against 0.747 (+2y),
  1.031 against 0.920 (+3y).
- **Pooled evaluation stays available**: both settings predict the same quantity on the same scale, so
  test predictions concatenate and score once, observation-weighted, with the depth-1 share stated
  (21.0% / 22.2% / 24.1%). An unweighted mean of the two settings' metrics would reweight the population
  by a factor of ~3.7 and must not be used.

### 7.2 Destination performance

Each setting keeps **one representation per position, setting and methodology across all approved
targets of that group**, as required.

- The information split is the cleanest of the two objectives: previous transitions 66.1% versus 5.2%,
  and development, consistency and trajectory families defined exactly by the partition.
- **Economic history is the weak point**: ≥2 valuations exist for only **84.1%** of the 2–5 stratum, and
  **11.1%** of all arrivals have no valuation anywhere in the five-slot window. These carry availability indicators
  (§8, §3.3) in both architectures.
- **GK is the one cell where I would not claim sufficiency for evaluation** (308 test arrivals, 6
  targets). Two honest options: keep all 32 cells and state the GK limitation ex ante, or leave GK
  unified and carry 31 cells. **I recommend the first** — a uniform architecture with a stated power
  limitation is easier to defend in a thesis than a position-specific exception, and §14.6 already has
  the vocabulary for a weakly-licensed claim.

### 7.3 Coherence across the three objectives

**This is a real methodological gain, and it is the brief's own argument.** After the change, §6.1 reads
as one rule — *two information settings, four positions, per objective* — instead of one rule for
classification and a different one for everything else. The paper's methods section states the
architecture once. Representation cells become symmetric at 8 per objective-version (Classification A 8,
Classification B 8, market value 8, destination 8). The cost of that coherence is the §6.4 restriction
arm (§6.4 above) and the rule that cross-setting differences are never read as an information
contribution (§9, condition 3).

---

## 8. Measured versus theoretical — the explicit separation

| claim | status |
|---|---|
| Depth-1 is 21.0–24.1% of market-value observations and 21.1% of arrivals | **measured** |
| Depth-1 cells hold 1,541–18,005 observations; all exceed the accepted classification RS1 populations | **measured** |
| 22.0–30.0% of a multi-season final vector is history-only, in this project's precedent | **measured** (on the preliminary pools, by one methodology — §5.1 caveat) |
| Adaptive history features are computable for ~100% of the 2–5 stratum; fixed five-slot ones for ~⅓ | **measured** |
| Remaining 2–5 gaps are genuine coverage, not depth (`Penalty conversion, %` 12.9–15.2%; economic history 84.1–95.0%) | **measured** |
| Screening statistics in a unified cell are computed on 100% / 79.9% / 34.4% of rows | **measured** |
| A single-season MALMAS schema is 0.43× a multi-season one | **measured** |
| The strata differ in age, era and tier composition; most of the target-level difference is composition | **measured** |
| §6.4's restriction curve cannot reach depth 1 under separation | **follows from the approved design**, not from data |
| A dedicated RS1 cell will cause MALMAS to discover snapshot features a unified cell would miss | **theoretical** — pilot question 6, then the predictive evaluation |
| Classical and LLM arms produce better feature groups per setting | **theoretical** — requires the downstream evaluation |
| Separate models predict depth-1 observations better than one unified model | **theoretical, and deferred by §15.3.** The variance decomposition (binary stratum adds 0.4–0.8% over age × tier) is weak evidence *against* a large gain |
| Two settings improve methodological coherence | **a design judgement**, not a measurement |

**The honest summary: the measurements establish feasibility and shape — sufficiency, computability,
cost and the size of the undefined block — but they do not establish that separation predicts better.
Nothing available at this stage could. The recommendation rests on the quality of the delivered
representation and on coherence, with the measurements showing that the separation is affordable, that
every cell is large enough to develop, and that the multi-season vector can be made structurally
complete.**

---

## 9. Four conditions attached to the recommendation

1. **Depth-adaptive feature forms remain mandatory inside the 2–5 representation.** Without them
   separation buys only the depth-1 case and leaves the 2–5 vector undefined for 58–68% of its rows on
   any five-slot family. Every history feature is a reduction over available slots with a declared
   `min_slots_required`; fixed-slot expressions are rejected where an adaptive form exists;
   `n_obs_seasons`, `span_years` and `n_gap_years` stay in the 2–5 vector.
2. **The §6.4 restriction experiment is re-scoped in writing, now:** depths 2–5 only for market value and
   destination, with the single-season setting reported separately as a different representation — the
   treatment Version A already receives.
3. **No cross-setting difference may be reported as an information-contribution result.** The two
   settings are different populations (season TV distance 0.31–0.37, tier 0.08–0.13, 38.7–47.8% of
   depth-1 rows aged ≥24, 24–30% in the window-opening season) and 55–56% / 25% of players appear in
   both. Cross-setting comparison is a difficulty curve, like Version B's, and §14.6 should say so.
4. **Destination GK depth-1 is declared under-powered for evaluation in advance** (308 test arrivals, 6
   targets), and its three-way comparison reported with explicit uncertainty.

**And one addition to the pilot, which is what makes the main theoretical claim falsifiable before any
production run:** §16.3 question 6 — *does a single-season cell actually produce a different and useful
candidate pool?* Measured on one position as the overlap between the RS1 cell's accepted candidates and
the snapshot candidates accepted by the unified cell, plus the share of 2–5 candidates with
`min_slots_required ≤ 2`. If the RS1 pool is a near-duplicate of the unified cell's snapshot candidates,
the separation is delivering vector hygiene only — still a valid reason, but a smaller one, and the
decision should be revisited before committing 32 runs.

---

## 10. The diff this implies (for approval — not applied)

| § | change |
|---|---|
| §6.1 | market value and destination move to **two representation types** per position — single-season and shared 2–5 — each shared across horizons (market value) and across that group's targets (destination). The "why unified for the other two" paragraph is replaced by the final-vector rationale of §5.1 here |
| §6.3 | add the obligation: history features are available-slot reductions with declared `min_slots_required`; fixed-slot expressions rejected where an adaptive form exists |
| §6.4 | restriction curve re-scoped to depths 2–5 for market value and destination; the depth-1 setting reported separately |
| §7.13 | record the single-season schema sizes (5,953 / 20,166 / 20,165 / 19,258 chars) alongside the multi-season ones |
| §9 | record the adaptive-form obligation as a prompt-level requirement — **not** a change to MALMAS's generation mechanism, router, memory or acceptance rule |
| §12 / §10.6 | one selection process and one budget **per cell and setting**; screening statistics within a cell computed on a common row set |
| §14.5 | development and test sizes split by setting (depth-1 shares 21.0% / 22.2% / 24.1% / 21.1%) |
| §14.6 | add: a cross-setting difference is not an information-contribution result; destination GK single-season is weakly licensed |
| §14.7 | add a **candidate depth audit**: `min_slots_required` and defined-share recorded for every accepted candidate |
| §15.1–15.3 | 24 → **32** cells, 24 → **32** MALMAS runs, 24 → **32** LLM-Select, 48 → **64** statistical selections, 72 → **96** final representations |
| §15.4 | **correction**: the stated RS1 widths (GK 54, DEF 154, MID 154, FWD 148) include the 12 structural columns the same sentence says RS1 does not carry. In a single-season cell `obs_s1..5`, `g1..4`, `n_obs_seasons`, `span_years` and `n_gap_years` are constant and are removed by the §10.5 constant-column guard, so the effective widths are **2M: GK 42, DEF 142, MID 142, FWD 136** |
| §16.3 | add pilot question 6 (§9 above) |
| §3.3 | **correction** carried from revision 1: the destination depth row counts any season with minutes > 0; on qualifying seasons it is 1 → **22,344** · 2 → 21,180 · 3 → 17,225 · 4 → 13,582 · 5 → 31,523 |

---

## 11. Limitations

- **The history share of 22–30% is a precedent, not a prediction** (§5.1 caveat). If the research vectors
  turn out to be 10% history, the main argument weakens; if 50%, it strengthens. The pilot can estimate
  it from the first cell generated.
- **The destination target comparison of revision 1 is at the player-season grain**, not the destination
  spell; levels are indicative.
- **The two operational generations chose unified vectors** with expanding history and an explicit
  observed-season count, "validated at scale" (§6.2). That is the only large-scale evidence available on
  this exact choice and it points the other way. It is production evidence, not a controlled comparison —
  no such comparison exists — but it belongs in the record.
- **No predictive evidence exists either way.** Every claim about which architecture predicts better is
  deferred to the downstream stage by §15.3, and this document does not make one.
- **77 / 48 / 34 market-value anchors and 1 arrival** could not be joined to the §2.1 identification rule
  and were set aside; re-keying the objective populations remains the §16 prerequisite.

---

## Appendix — provenance

| script | establishes |
|---|---|
| `d01_depth.py` | depth structure of both objectives; asserts 427,558 / 111,935 and reproduces the published horizon and arrival counts |
| `d02_profile.py` | composition, left censoring, terminal vs transitional, structural missingness, 80/20 cell sizes |
| `d03_conditional.py` | market-value conditional gaps and the η² decomposition |
| `d04_dest_targets.py` | the two depth definitions reconciled; the 36 destination targets by stratum |
| `d05_conditional_targets.py` | the 36 targets conditioned on destination season × destination tier |
| `d06_finalvector.py` | adaptive-feature computability at depths 2–5, genuine versus structural gaps, transition history |
| `d07_vector_shape.py` | the history share of the preliminary final vectors, and the single-season MALMAS schema size |

Reproduced from the approved document before use: market value 240,019 / 190,232 / 148,987 (§4.7),
destination 105,855 / 49,468 (§3.3), shared population 427,558 / 111,935 (§2.6.1), multi-season schema
13,801 / 46,630 / 46,625 / 44,626 chars (§7.13).
