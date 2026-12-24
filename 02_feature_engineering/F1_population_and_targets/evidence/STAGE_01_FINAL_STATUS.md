# Stage 1 — Final Status

> **Still frozen and still authoritative.** A **versioned additive layer** now sits beside it for one
> objective: `enriched_v1_career_classification/` (built and validated 2026-12-19, 147 checks, 0
> failed). It is a copy of the 16 career-classification datasets with approved columns appended —
> **no frozen file was modified and every pre-existing value is byte-identical.**
>
> - **Career classification** reads `enriched_v1_career_classification/data/` and takes field roles
>   from that directory's `FIELD_ROLE_REGISTRY_v1.csv` and `INPUT_SPECIFICATION_v1.json`.
> - **Market value and destination performance** are untouched: they continue to read `data/` and
>   `STAGE_01_COLUMN_REGISTRY.csv` / `STAGE_01_INPUT_SPECIFICATION.json`, which remain authoritative
>   for them. In particular the exposure role correction (`minutes` / `matches` as predictive
>   inputs) is scoped to career classification only.
>
> See `enriched_v1_career_classification/README.md`.

**Presented for approval · 19 December 2026**

This document closes Stage 1. It is the authoritative statement of the research data infrastructure.
Where it disagrees with `STAGE_01_REPORT.md`, `STAGE_01_FINAL_RECONCILIATION.md` or
`STAGE_01_APPROVED_CORRECTIONS.md`, this document is correct and those are superseded for the
destination-performance figures; the classification and market-value figures agree across all four.

It has five parts:

| part | what it is |
|---|---|
| **[I](#part-i--the-final-approved-construction)** | the final approved construction — every decision applied, every figure verified |
| **[II](#part-ii--representation-of-transfers-between-competitive-levels)** | an assessment of how the population represents transfers between competitive levels |
| **[III](#part-iii--the-single--and-multi-season-settings)** | whether the single/multi-season separation is still justified, and whether unifying stays available |
| **[IV](#part-iv--the-720-minute-counterfactual)** | the 720-minute counterfactual, descriptive only |
| **[V](#part-v--the-32-datasets-as-stage-2-will-find-them)** | **the closing inspection: what each of the 32 saved datasets contains, read from the files** |

Parts II–IV are assessments of the population as it stands. **No balancing, sampling, additional
exclusion rule, threshold change or architectural change was made in any of them.** Work stayed inside
`stage_01_data_construction/`. Sagi's handover package was opened read-only and not modified. No
external artifact was published. Stage 2, classical feature construction, MALMAS, LLM-Select,
statistical feature selection, model training and paid API experiments were not begun.

**Part V is new in the freeze pass.** It documents every dataset against the approved methodology,
reading the parquet files rather than this document, and it records the corrections that pass made —
including **two genuine defects in the column registry** that would have reached Stage 2 as wrong
metadata, and **four figures in this document that were wrong**. Those are collected in
[§28](#28-what-the-freeze-pass-corrected) and each is corrected in place where it appeared.

---

# Part I — The final approved construction

## 1. Headline

| | |
|---|---|
| **destination-performance observations** | **92,902** |
| **distinct players** | **47,375** |
| datasets | **32**, 372,761 rows, 200.2 MB |
| validation | **233 checks pass, 0 fail** (v01 41, v02 114, v03 37, **v04 41**) |
| classification A | **2,101 players × 4 depths** — unchanged |
| classification B | **9,712** observations, 3,754 players — unchanged |
| market value | **261,743** observations, 69,943 players — unchanged |

## 2. The four approved decisions, applied and verified

| | decision | applied where | effect | assertion |
|---|---|---|---|---|
| **U6** | exclude the 26 observations on the nine verified internal club-family or club-alias pairs; **do not** extend to the five legal-form pairs or add broader club-merging rules | `s07_destination.py` — an explicit nine-pair list, not a rule | **−26** | `v03` **P11a**: 26 would otherwise have been admitted, **0 survive** |
| **U7** | exclude the 24 observations whose reconstructed relationship the evidence contradicts or does not support | `s07_destination.py` — the U3 grading rule, reproducible, not an id list | **−24** | `v03` **P11b**: 24 would otherwise have been admitted, **0 survive** |
| **U8** | document the difference between the PLI's position resolution and the backward-only procedure prediction requires; do not modify the handover package | [`STAGE_01_PLI_POSITION_RESOLUTION_NOTE.md`](STAGE_01_PLI_POSITION_RESOLUTION_NOTE.md) | documentation | `v03` **P10**: 132 carried groups, **0 from a later season** |
| **U9** | exclude the 23 destination observations with no measurable prediction target | `s10_assemble.py` — after the targets are attached, which is the first point measurability is known | **−23** | `v03` **Y3**: **0 rows** with no measurable target |

**The expected final population of 92,902 is confirmed against the rebuilt datasets.** The three
exclusion sets are pairwise disjoint — 26 + 24 + 23 = 73 — and 92,975 − 73 = 92,902, which is exactly
the row count across the eight saved destination datasets, the number of distinct `obs_id` values in
them, and the number `k06` reads back from disk.

### U6 — how the nine pairs are encoded

They are written out explicitly in `s07_destination.py`, so the exclusion is auditable and cannot widen:

```
Real Madrid Castilla → Real Madrid      Real Madrid C → Real Madrid Castilla
Sevilla Atlético → Sevilla              Juventus Next Gen → Juventus
Hammarby Talang → Hammarby              Osasuna ↔ Osasuna Promesas
Osasuna B ↔ Osasuna Promesas            Barcelona B → Barcelona Atlètic
```

Two of the nine (Barcelona B ↔ Barcelona Atlètic, Osasuna B ↔ Osasuna Promesas — 14 observations) are an
alias pair naming **one** reserve team rather than a first-team move. The five legal-form pairs are
**not** included, as instructed: that reading contains a genuine false positive — SD Logroñés and UD
Logroñés are different clubs, with zero squad concurrency — and applying it would collapse 5,948 club
identities to 5,937, moving the whole population.

### U7 — the rule, not a list

An arrival whose ordering rests on the minutes fallback at one end is graded, and two classes are
excluded:

- **D — likely wrong (23).** Career continuity gives a verdict and that verdict contradicts the named
  endpoint: the adjacent period intersects the uncertain one in **exactly one** club, and that club is
  the one named, so it must have been that period's first (or last) spell instead. Where the
  intersection holds two or more clubs, continuity gives no verdict and nothing is inferred.
- **E — wholly unsupported (1).** No timing evidence, no Transfermarkt record on either side, no
  continuity on either side, and the season windows do not separate the two spells.

What remains is **1,603 fallback-dependent observations (1.73%)**, every one of them in a supported
class: **A** the pair is on record at Transfermarkt (25), **B** corroborated by career continuity (16),
**C** the direction is fixed by the real competition season windows and only the endpoint club is
inferred (1,562).

## 3. The complete numerical reconciliation

### 3.1 Sequential — each step applied to the survivors of the previous

| step | observations | change | kind |
|---|---|---|---|
| club-seasons across every competition (`s06`) | 911,079 | | universe |
| senior club-seasons, youth competitions removed | 810,397 | −100,682 | eligibility rule |
| **all distinct consecutive club transitions — the starting population** | **304,914** | | universe |
| reaching 900 destination minutes in the **approved** scope (D4) | 136,514 | −168,400 | eligibility rule |
| both sides holding football in an approved competition | 130,099 | −6,415 | eligibility rule |
| within one season of each other (the primary stratum) | 117,746 | −12,353 | eligibility rule |
| meeting D2 Rule 1 — arrival evidence where the spells are concurrent | 114,459 | −3,287 | identification |
| whose source season is an eligible player-season (≥450 min) | 98,792 | −15,667 | eligibility rule |
| with ≥450 approved minutes **before** the cutoff (D3) | 93,265 | −5,527 | eligibility rule |
| whose positional group resolves from pre-transfer information (D1) | 93,165 | −100 | identification |
| excluding internal first-team / reserve-team movements (U1) | 92,975 | −190 | **exclusion** |
| excluding internal movements between two **named** sides of one club (U6) | 92,949 | −26 | **exclusion** |
| excluding contradicted or unsupported reconstructions (U7) | 92,925 | −24 | **exclusion** |
| excluding observations with no measurable target at all (U9) | **92,902** | −23 | **exclusion** |
| **final — the saved datasets** | **92,902** | ±0 | |

### 3.2 From the original estimate to the final population, by cause

The brief asks that excluded observations, newly recovered observations, corrected relationships and
changed eligibility rules be distinguished. They are different in kind and they move in both directions.

| revision | population | net | what happened |
|---|---|---|---|
| the original construction report | 96,555 | | before the shared-population correction |
| after the shared-population correction | 96,494 | −61 | an **eligibility** correction |
| after the corrections round (U1–U5) | **92,975** | **−3,519 net** | decomposed below |
| after U6 | 92,949 | −26 | **exclusion** |
| after U7 | 92,925 | −24 | **exclusion** |
| after U9 | **92,902** | −23 | **exclusion** |

The −3,519 is a net figure and hides the largest movement in the whole of Stage 1:

| component | direction | observations | kind | how it is known |
|---|---|---|---|---|
| internal first-team / reserve-team movements (U1) | removed | **−190** | **exclusion** | **measured** directly in `s07` |
| concurrent moves that become identifiable once each spell sits at its evidenced time, and so now satisfy D2 Rule 1 | **recovered** | **+1,846** | **corrected relationship** | **measured**: the within-season population, **714 → 2,560** |
| arrivals whose pair ceases to exist once spells are ordered by evidenced time — the two clubs were never consecutive | removed | −5,175 | **corrected relationship** | **a residual**, not an identification: −3,519 net, less U1, less the recovery. **Superseded by §3.2a** |

**Nothing was excluded for being uncertain.** The losses are pairs the corrected chronology shows were
never a transfer between those two clubs; the gains are real transfers the previous ordering had made
unusable. The within-season figure went from **714 to 2,560** on an **identical** 450-minute threshold,
purely from that correction — the funnel is unchanged (9,607 candidate pairs inside one competition
season → 6,320 carrying the arrival evidence Rule 1 requires → 2,560 clearing the exposure and
eligibility conditions).

### 3.2a The chronology correction, measured pair by pair

The −5,175 above was arithmetic: the net change with the two measured components subtracted from it.
A residual is not an identification, and presenting it in the same table as two measured figures
overstated what was known. `investigation/m05_chronology_decomposition.py` replaces it by **re-running
the archived pre-correction `s07`** — kept verbatim at
`scripts/_archive_s07_destination_PRE_CORRECTION.py` — against the **same** intermediate layers, then
differencing the two admitted populations one transfer relationship at a time. A relationship is
`(pid, season_s, club_s, season_d, club_d)`: exactly what the ordering rule decides. The archive is
run with two asserted path substitutions and no other change, so the rule it applies is the original
one by construction, and every output is written under `investigation/out/m05_*`.

**One caveat stated plainly.** The archive is re-run on the **current** intermediate layers, which were
themselves corrected after it was archived. Its baseline here is therefore **not** the historically
reported 96,494; it is **101,224** — what the original ordering rule yields once everything else is
correct. That is the better comparison for this question, because it holds everything except the
ordering rule and U1/U6/U7 constant, but it is not the same quantity as the 96,494 in §3.1 and the two
must not be read as one series.

| | relationships | how known |
|---|---|---|
| admitted under the **original** ordering rule, on current inputs | **101,224** | measured (48,963 players) |
| admitted under the **approved** rule, with U1, U6 and U7 applied | **92,925** | measured (47,386 players) |
| relationships admitted before and **not** after | **−18,825** | **each one individually identified** |
| relationships admitted after and **not** before | **+10,526** | **each one individually identified** |
| relationships admitted under both, unchanged | 82,399 | measured |

**The ordering rule did not shave about five thousand transfers off the edge of the population. It
rewrote 29,351 transfer relationships** — 18,825 out, 10,526 in — of which −8,299 is merely the net.
Each removal is attributed by looking the relationship up in the post-correction table and reading the
reason off that row:

| why a relationship was removed | count |
|---|---|
| **the pair ceased to exist** — ordered by evidenced time, those two clubs were never consecutive | **16,866** |
| the pair survives but now fails source eligibility or exposure | 1,494 |
| U1 internal club movement | 378 |
| the pair survives but the position could not be resolved | 26 |
| U7 contradicted or unsupported reconstruction | 24 |
| U6 internal club alias movement | 19 |
| the pair survives but now fails D2 Rule 1 | 18 |
| **total** | **18,825** |

| why a relationship was recovered | count |
|---|---|
| the pair **did not exist** under the original ordering — cross-season | 8,101 |
| the pair **did not exist** under the original ordering — within-season | 1,808 |
| the pair existed but was not admitted — cross-season | 606 |
| the pair existed but was not admitted — within-season | 11 |
| **total** | **10,526** |

The pre-correction run offers no comparable within-season count: its only within-season concept,
`within_season_datable`, was itself an admission condition, so it is true on all 101,224 admitted rows.
That absence **is** the finding — the original rule could not represent a within-season move unless both
spells carried a date.

So the honest statement of what §3.1 measures: **−190 (U1), −26 (U6), −24 (U7) and −23 (U9) are
exclusions, individually identified. Everything else is the chronology correction, and its effect is
the 29,351-relationship rewrite above, not a net subtraction.**

### 3.3 Why the chronology changed

Investigating the U3 residual exposed a defect the earlier briefs had not anticipated. The spell sort
ranked every **dated** spell ahead of every undated one — but a recorded Transfermarkt arrival date marks
the club the player moved **to**, so pairs inverted. Scored against independent ground truth (the 7,949
two-club periods in which Transfermarkt records a move directly between two of the period's own clubs,
which states the true order outright and is used by none of the rules scored):

| rule | correct | accuracy |
|---|---|---|
| **dated spells first — the previous build** | 3,473 | **43.69%** |
| **each spell at its evidenced time — adopted** | 7,634 | **96.04%** |
| continuity first, then timing | 7,650 | 96.24% |
| minutes alone | 3,613 | 45.45% |

Where exactly one club of a period is dated — the stratum that caused the inversions — the old rule was
right **4.6%** of the time and the adopted rule **95.5%**. Fallback dependence fell from 10,264
observations to 1,603.

## 4. Verification of the final artifacts

Every item the brief lists was checked against the saved files, not against an intermediate frame.

| artifact | verification | result |
|---|---|---|
| **datasets** | 32 files on disk; rows re-counted; `obs_id` uniqueness | 32 files, 372,761 rows; 92,902 destination rows = 92,902 distinct `obs_id` |
| **manifests** | `datasets.csv` row count against each file; `fingerprints.json` size and SHA-256 against each artifact | **0 disagreements**, 45 of 45 fingerprints current |
| **input specification** | per-cell allow-list read back off the saved schemas | 0 destination-side, 0 outcome, 0 post-transfer-capable valuation columns in any allow-list |
| **column registry** | every column classified; the allow-list flag and the six brief categories | **0 unclassified** |
| **targets** | 10,800 stored target values rebuilt from the spell layer and compared value by value | **0 mismatches** |
| **positional assignments** | every admitted group resolved from pre-transfer information; carry direction | 90,342 from the source season, 2,560 from pre-cutoff spells; 132 carried, **0 from a later season** |
| **historical slots** | slot blocks rebuilt from the original competition-level exports | 45,350 of 45,350 reproduced from approved rows alone, **0 contaminated** |
| **temporal boundaries** | no pair with the destination season label below the source; none whose destination season ends before the source season starts; no pre-transfer valuation dated after its transfer | 0, 0, 0 |
| **development/test assignment** | all 121,072 (split group, player) pairs across the 32 datasets | **0 players assigned to two different splits** |

### The column registry, by the six categories the specification distinguishes

| category | column occurrences |
|---|---|
| approved raw predictive information | **6,520** — and exactly these carry `in_predictive_allow_list` |
| historical structure and availability | 6,236 |
| eligibility and validation metadata | 924 |
| identifiers | 472 |
| known destination context | 216 |
| actual prediction targets | 152 |
| **unclassified / unmapped** | **0** |

14,520 column occurrences across the 32 datasets. Six columns added by U6 and U7 carry roles of their
own: `internal_club_alias_move` and `ord_unsupported_or_contradicted` are
`population_eligibility`, and `u3_class`, `ord_fallback_dependent`, `ord_continuity_contradicts` and
`ord_continuity_corroborates` are `validation_provenance` — they grade **our records**, not the
football, so none is ever a predictive input. `dst_minutes` and `dst_matches` remain
`population_eligibility`: never an input and never a prediction objective.

### The three validation suites

| suite | PASS | FAIL | INFO | covers |
|---|---|---|---|---|
| `v01_validate.py` | **41** | **0** | 22 | construction, `s01`–`s11`, reproducibility |
| `v02_validate_corrections.py` | **114** | **0** | 17 | the approved corrections, per dataset |
| `v03_source_level.py` | **37** | **0** | 5 | competition scope (S), chronology (T), the §2 confirmations (U), prediction-time information (P), target correctness (Y) |

The five `v03` INFO items are measurements, not deferred failures: 97 observations whose consolidated
minutes exceed their approved minutes (the excluded football, which §5 proves reaches no metric); 56
pairs opening earlier at the destination and 2,623 closing no later (cross-calendar overlap, which D2
retains rather than excludes); 7,058 cross-calendar observations admitted; 65 within-season observations
drawing exposure from more than one pre-cutoff club; 6,539 observations with no pre-transfer valuation,
preserved missing.

## 5. The other three objective families are unaffected

`s01`–`s06` and `s08` were not touched, so the classification and market-value populations could not
move. `k06` confirms they did not:

| family | observations | players | status |
|---|---|---|---|
| classification A | **8,404** | **2,101** | 2,101 at each of the four depths; 6,612 Regular / 1,496 Elite / 296 Superstar across the four = **1,653 / 374 / 74 per depth** |
| classification B | **9,712** | 3,754 | unchanged |
| market value | **261,743** | 69,943 | unchanged; `mv_end_eur` remains its approved anchor |

Only `s07`, `s09`, `s10`, `s11`, the column registry and the input specification were rebuilt.

## 6. The destination population in full

### Positional and history setting

| position | multi | single | total | players |
|---|---|---|---|---|
| DEF | 27,337 | 7,274 | **34,611** | 18,761 |
| MID | 21,312 | 5,730 | **27,042** | 16,107 |
| FWD | 19,798 | 5,671 | **25,469** | 14,492 |
| GK | 4,364 | 1,416 | **5,780** | 3,333 |
| **all** | **72,811** | **20,091** | **92,902** | 47,375 |

### Transfer types

| | observations | share |
|---|---|---|
| cross-season | 90,342 | 97.24% |
| within-season (one competition season in real time) | 2,560 | 2.76% |
| cross-calendar (different season formats) | 7,058 | 7.60% |
| a return to a previously held club | 6,981 | 7.51% |
| ordering used the minutes fallback at one end | 1,603 | 1.73% |

Evidence: verified 25,836, corroborated 46,303, inferred 20,763. Season gap: 0 → 5,543, 1 → 87,359.

### Target availability — the 36 approved targets

| position | setting | observations | targets | mean present | every target | none |
|---|---|---|---|---|---|---|
| DEF | multi | 27,337 | 10 | 10.000 | 27,337 | **0** |
| DEF | single | 7,274 | 10 | 10.000 | 7,273 | **0** |
| MID | multi | 21,312 | 10 | 10.000 | 21,311 | **0** |
| MID | single | 5,730 | 10 | 10.000 | 5,730 | **0** |
| FWD | multi | 19,798 | 10 | 9.998 | 19,793 | **0** |
| FWD | single | 5,671 | 10 | 9.993 | 5,666 | **0** |
| GK | multi | 4,364 | 6 | 5.995 | 4,357 | **0** |
| GK | single | 1,416 | 6 | 6.000 | 1,416 | **0** |

### Transfer-time economic information

| | observations | share |
|---|---|---|
| with a valid pre-transfer valuation | **86,363** | **92.96%** |
| without one — **preserved as missing**, never substituted | 6,539 | 7.04% |

43,892 players carry at least one valuation. By setting: multi 94.67–95.45%, single 84.67–86.23% — a
depth-1 observation is a player's first qualifying season, and Transfermarkt begins valuing players
slightly later than Wyscout begins recording them. Within-season 95.2%, cross-season 92.9%;
cross-calendar 96.23%, same-calendar 92.67%.

Lag from valuation to transfer: median **29 days**, quartiles 14 and 85, 5th/95th percentiles 3 and 394,
maximum 5,001; **0 valuations dated after their transfer**. Same day 170 · 1–30 d 44,763 (51.8%) ·
31–90 d 20,934 (24.2%) · 91–182 d 7,421 (8.6%) · 183–365 d 7,818 (9.1%) · 1–2 y 2,966 (3.4%) ·
over 2 y 2,291 (2.7%).

What the correction replaced: **15,547 observations (16.73%)** whose source season-end valuation
post-dates the transfer — **15,206** replaced by a genuine pre-transfer valuation, **341** not
recoverable and left missing; 60,617 needed no replacement.

### The D1 redistribution, on the final saved population

**12,825 of 92,902 (13.80%)** have a pre-transfer positional group differing from the destination-season
group the previous build used.

| destination-season group ↓ / pre-transfer group → | DEF | FWD | GK | MID | total |
|---|---|---|---|---|---|
| DEF | 32,525 | 981 | 1 | 1,488 | 34,995 |
| FWD | 693 | 20,243 | 1 | 4,020 | 24,957 |
| GK | 0 | 3 | 5,776 | 1 | 5,780 |
| MID | 1,393 | 4,242 | 2 | 21,533 | 27,170 |
| **total** | **34,611** | **25,469** | **5,780** | **27,042** | **92,902** |

### The 32 datasets

| family | DEF multi | DEF single | FWD multi | FWD single | GK multi | GK single | MID multi | MID single |
|---|---|---|---|---|---|---|---|---|
| classification_A | 2,417 | 795 | 1,504 | 490 | 405 | 135 | 1,977 | 681 |
| classification_B | 2,293 | 1,431 | 1,444 | 912 | 395 | 255 | 1,826 | 1,156 |
| destination_performance | 27,337 | 7,274 | 19,798 | 5,671 | 4,364 | 1,416 | 21,312 | 5,730 |
| market_value | 76,634 | 20,546 | 50,426 | 15,294 | 15,432 | 4,978 | 61,194 | 17,239 |

---

# Part II — Representation of transfers between competitive levels

**An assessment of the existing population. Nothing was balanced, sampled or excluded.** Source:
`investigation/m01_tier_representation.py`, tables in `investigation/out/m01_*.csv`.

**All 92,902 observations carry both a source tier and a destination tier.** None is dropped from any
table below.

## 7. The source-tier × destination-tier matrix, tiers 1–8

| src ↓ / dst → | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| **1** | 2,627 | 669 | 482 | 634 | 159 | 124 | 45 | 30 |
| **2** | 628 | 3,013 | 503 | 778 | 1,051 | 769 | 162 | 19 |
| **3** | 395 | 496 | 3,584 | 639 | 429 | 987 | 774 | 146 |
| **4** | 531 | 789 | 772 | 7,290 | 1,130 | 2,216 | 1,282 | 254 |
| **5** | 82 | 822 | 351 | 938 | 6,738 | 984 | 1,218 | 204 |
| **6** | 106 | 516 | 781 | 1,729 | 927 | 14,245 | 1,501 | 967 |
| **7** | 45 | 130 | 563 | 1,006 | 998 | 1,263 | 11,120 | 1,927 |
| **8** | 29 | 22 | 119 | 159 | 166 | 794 | 1,281 | 7,764 |

**Every one of the 64 cells is populated. None is empty.** Unique players per cell follow the same
shape and are in `m01_tier_matrix_players.csv`; the percentage form is in `m01_tier_matrix_pct.csv`.

| | cells |
|---|---|
| empty | **0** |
| below 30 observations | 3 |
| below 100 observations | 7 |
| at least 500 observations | 41 |
| at least 1,000 observations | 19 |

The seven thinnest cells are all extreme jumps: 2→8 (19), 8→2 (22), 8→1 (29), 1→8 (30), 7→1 (45),
1→7 (45), 5→1 (82). These are rare events in football, not gaps in the data.

## 8. Direction and magnitude

| | observations | share | players |
|---|---|---|---|
| **upward** (to a better tier) | **16,438** | **17.69%** | 14,082 |
| **same tier** | **56,381** | **60.69%** | 35,543 |
| **downward** | **20,083** | **21.62%** | 16,544 |

By magnitude of the tier difference (negative = upward):

| −7 | −6 | −5 | −4 | −3 | −2 | −1 | **0** | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 29 | 67 | 355 | 1,320 | 3,306 | 5,056 | 6,305 | **56,381** | 7,353 | 6,090 | 4,158 | 1,956 | 432 | 64 | 30 |

Every magnitude from −7 to +7 is represented. Movements of one to three tiers — the range that carries
real information about adapting to a different competitive environment — hold **14,667 upward** and
**17,601 downward** observations.

## 9. By position and history setting

| position | upward | same tier | downward | upward % |
|---|---|---|---|---|
| DEF | 6,025 | 21,312 | 7,274 | 17.4% |
| FWD | 4,562 | 15,148 | 5,759 | 17.9% |
| GK | 1,078 | 3,490 | 1,212 | 18.7% |
| MID | 4,773 | 16,431 | 5,838 | 17.7% |

| setting | upward | same tier | downward | upward % |
|---|---|---|---|---|
| multi | 12,768 | 43,393 | 16,650 | 17.5% |
| single | 3,670 | 12,988 | 3,433 | 18.3% |

The directional mix is **remarkably stable** across positions (17.4–18.7% upward) and settings — no
position or setting is a different problem in this respect.

Inside the 24 position × setting × direction cells, the smallest unit a model would ever see:

| | DEF multi | DEF single | FWD multi | FWD single | GK multi | GK single | MID multi | MID single |
|---|---|---|---|---|---|---|---|---|
| downward | 6,089 | 1,185 | 4,683 | 1,076 | 981 | **231** | 4,897 | 941 |
| same tier | 16,541 | 4,771 | 11,600 | 3,548 | 2,576 | 914 | 12,676 | 3,755 |
| upward | 4,707 | 1,318 | 3,515 | 1,047 | 807 | **271** | 3,739 | 1,034 |

**Two of 24 cells fall below 500 observations, none below 100.** Both are **GK single** — 231 downward
and 271 upward.

## 10. Same tier: the same league or a different one

The brief asks these be distinguished, and they are very different populations.

| | observations | share of same-tier | players |
|---|---|---|---|
| **within the same league** | **49,907** | **88.52%** | 32,455 |
| **between different leagues at the same tier** | **6,474** | **11.48%** | 5,345 |

Across the whole population: **49,907 (53.72%) inside one league** and **42,995 (46.28%) between two
different leagues**. The same-league share of same-tier moves rises with tier number — 62.6% at tier 1,
94.8% at tier 6 — because the top tiers carry far more cross-border traffic.

This matters for Part II's core question. A same-tier, same-league move changes club environment without
changing competitive level; a same-tier, cross-league move changes country and style while holding
level. Both are present in quantity, and the **42,995 cross-league observations** are the ones that
carry information about adapting to a new footballing environment.

## 11. Leagues, countries and seasons

| | |
|---|---|
| distinct source competitions represented | **131 of 131** |
| distinct destination competitions represented | **131 of 131** |
| distinct countries, each side | **79** |
| observations whose country could not be mapped | **0** |

**Concentration is low.** The largest destination league is Serie C at **4.94%**; the top 3 hold 8.99%,
the top 10 hold **20.04%**, the top 20 hold 32.47%. The Herfindahl index is **0.0113** against 0.0076
for a perfectly even split across 131 competitions — close to even, and far from concentrated. The
source side is nearly identical (top 10: 20.59%, HHI 0.0114).

By country the concentration is naturally higher but still moderate: Italy 7.86%, England 7.10%, Spain
6.54%, Brazil 3.31%, Argentina 2.78%; the top 10 countries hold 40.65%, HHI 0.0281 against 0.0127 even.

**By destination season**, the population is well spread and grows with coverage:

| 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| 252 | 5,777 | 7,378 | 8,112 | 8,111 | 8,221 | 9,539 | 11,283 | 11,582 | 11,188 | 11,459 |

2015 is a boundary artefact — it is the panel's first season, so almost no prior season exists to be a
source, and its 252 observations also show an anomalous 48.4% upward share. **Every other season sits
between 16.4% and 18.8% upward**, so the directional mix is stable over time. 2015 is 0.27% of the
population and will not distort anything, but it should not be read as a season in its own right.

## 12. Evidence by transfer category

| direction | verified | corroborated | inferred | verified % |
|---|---|---|---|---|
| upward | 4,682 | 8,723 | 3,033 | 28.5% |
| same tier | 15,288 | 27,396 | 13,697 | 27.1% |
| downward | 5,866 | 10,184 | 4,033 | 29.2% |

**Evidence quality does not vary by category.** The verified share sits in a 2-point band across
directions, and across magnitudes it ranges 22–45% with no trend — the extreme jumps are, if anything,
slightly better evidenced (−7: 44.8%), because a long-distance move is more likely to be recorded.
Same-league and cross-league moves are comparably evidenced (verified 27.3% and 28.9%). **All 2,560
within-season observations are verified or corroborated — none is inferred**, which is D2 Rule 1 working
as approved.

## 13. Is there enough to learn performance change across environments?

| | |
|---|---|
| observations that change tier at all | **36,521 (39.31%)** |
| of those, verified or corroborated | **29,455 (80.7%)** |
| players with more than one observation | 24,960, holding 70,487 observations |

Observations per player: 22,415 players have one, 12,852 two, 6,821 three, 3,180 four, 1,350 five, and
757 have six or more (maximum 11).

**Correction — what 15,488 actually counts.** An earlier version of this section reported *"players
observed moving in both directions at some point: 15,488"*, which cannot be true: only **14,082** players
have any upward observation at all, so no subset of them can number 15,488. The figure was produced by
`direction.nunique() > 1` — players appearing under **more than one of the three direction categories**,
which includes *upward + same-tier* and *downward + same-tier*. It was mislabelled, not miscomputed. The
measured decomposition:

| | players |
|---|---|
| at least one **upward** observation | 14,082 |
| at least one **same-tier** observation | 35,543 |
| at least one **downward** observation | 16,544 |
| **both an upward and a downward observation** — what "both directions" should mean | **5,918** |
| upward and same-tier, never downward | 3,951 |
| downward and same-tier, never upward | 5,619 |
| of the 5,918, those also seen moving same-tier | 3,306 |
| **in more than one of the three categories** — what 15,488 was | **15,488** = 5,918 + 3,951 + 5,619 |
| any tier change at all, in either direction | 24,708 |

The figure that matters for learning a performance change across environments is the **5,918 players
observed moving in both directions** — smaller than reported, and a genuine constraint on any
within-player identification of a directional effect. It is not small in absolute terms, and 24,708
players are observed changing tier at least once, but a claim that the population supports
within-player comparison of an upward against a downward move rests on 5,918 players, not 15,488.

### Assessment

**The population supports the research question.** Specifically:

1. **No competitive transition is missing.** All 64 tier pairs are populated, all 15 magnitudes from −7
   to +7 are present, and all 131 approved competitions and 79 countries appear on both sides.
2. **The directional balance is workable and stable.** 17.7% upward / 60.7% same / 21.6% downward, with
   36,521 tier-changing observations. The mix barely moves across positions, settings and seasons. It
   is *unbalanced* in the sense that same-tier moves dominate — but that is what the transfer market
   actually looks like, and 36,521 is a large absolute number.
3. **Concentration is not a problem.** The top destination league holds 4.94% and the top 10 hold 20%.
   This is not a population dominated by a handful of leagues.
4. **One genuinely thin area: GK single.** 231 downward and 271 upward observations. Goalkeepers are a
   sixteenth of the population and depth-1 goalkeepers a quarter of those, so this is arithmetic rather
   than a defect — but any claim about how a single-season goalkeeper's performance changes with
   competitive level will rest on a few hundred observations.
5. **A structural caution rather than a gap.** 88.5% of same-tier moves stay inside one league. A model
   that conditions only on *tier change* will therefore see "no change" for 53.7% of the population,
   most of which is in fact a change of club but not of league. The source and destination competition
   identities are retained as known context, so this is addressable in feature engineering — it is
   flagged here so it is not discovered later.
6. **2015 should be treated as a boundary season**, not a sample.

**What this cannot establish.** Whether the available signal is *learnable* — whether a model can
predict performance change from these inputs, and how much of the variance in a destination metric the
competitive transition explains — is a predictive question. It requires experiments Stage 1 does not run.

---

# Part III — The single- and multi-season settings

**Sections 4 and 5 of the brief.** Source: `investigation/m02_setting_sufficiency.py`, tables in
`investigation/out/m02_*.csv`. No model was trained and no feature generated.

## 14. What the separation actually costs and buys

The separation does **not** change how many observations exist. A player-season is depth 1 or depth 2+;
unifying would concatenate the two sets, not grow them. What it changes is **which training population
each parameter is estimated from** and **how much structural missingness the representation carries**.

| | market value | destination performance |
|---|---|---|
| single-setting observations | 58,057 (**22.2%**) | 20,091 (**21.6%**) |
| multi-setting observations | 203,686 | 72,811 |
| unified | 261,743 in 4 datasets | 92,902 in 4 datasets |
| input columns, single | 34–84 | 43–93 |
| input columns, multi | 154–404 | 153–403 |

Unifying means every single-setting row carries the s2–s5 blocks as missing. For a MID destination
dataset that is **81 metric columns × 4 slots = 324 columns missing on 21.6% of the rows**, by
construction and not by accident.

## 15. Market value — per position, setting and horizon

All 24 cells, development population carrying the target:

| position | setting | y_1 | y_2 | y_3 | inputs | dev obs per input (y_1) |
|---|---|---|---|---|---|---|
| DEF | multi | 57,351 | 44,593 | 33,818 | 404 | 142 |
| DEF | single | **14,460** | 12,013 | 10,211 | 84 | **172** |
| MID | multi | 46,083 | 36,072 | 27,682 | 404 | 114 |
| MID | single | **12,258** | 10,165 | 8,700 | 84 | **146** |
| FWD | multi | 37,955 | 29,806 | 22,904 | 389 | 98 |
| FWD | single | **10,689** | 9,067 | 7,675 | 81 | **132** |
| GK | multi | 11,084 | 8,611 | 6,606 | 154 | 72 |
| GK | single | **3,311** | 2,761 | **2,343** | 34 | **97** |

| | |
|---|---|
| cells with fewer than 500 observations carrying the target | **0** |
| cells with fewer than 500 **development** observations | **0** |
| cells with fewer than 1,000 development observations | **0** |
| cells whose development population is smaller than its input count | **0** |

Target coverage falls with horizon as expected (y_1 83.0–93.9%, y_3 53.9–63.0%), because a +3-year
valuation needs the player still to be recorded three years later.

**Correction — the minimum observation-to-input ratio is 43:1, not 69:1.** An earlier version of this
section named *"GK single y_3 at 2,343 development observations against 34 inputs — still a 69:1 ratio"*
as the family's worst case. That is the smallest **absolute** development population, which is not the
same thing as the worst **ratio**: GK single also has the fewest inputs. Computed over all 24 cells, the
ratio minimum is:

| position | setting | horizon | dev obs with target | inputs | ratio |
|---|---|---|---|---|---|
| **GK** | **multi** | **y_3** | **6,606** | **154** | **43:1** |
| GK | multi | y_2 | 8,611 | 154 | 56:1 |
| FWD | multi | y_3 | 22,904 | 389 | 59:1 |
| MID | multi | y_3 | 27,682 | 404 | 69:1 |
| GK | single | y_3 | 2,343 | 34 | 69:1 |

The worst cell in the market-value family is therefore **GK multi at the three-year horizon: 43
development observations per raw input.** The conclusion is unchanged — 43:1 is still a comfortable
ratio for feature *discovery* on raw inputs — but the number that was reported was the wrong one, and
every later restatement of "69:1" in this document has been corrected to 43:1.

Target distributions are well dispersed in every cell (log-ratio standard deviation 0.50–1.06, 5th–95th
percentile spans of roughly 1.5 to 3.5 log points), so no cell is degenerate.

### Recommendation — market value: **retain the separation**

The evidence is one-sided. Not one of the 24 cells is sparse by any threshold, the worst
observation-to-input ratio in the family is **43:1** (GK multi, y_3), and the single setting is a
substantial population in its own right (58,057 observations; 20,546 for DEF alone).

The case *for* unifying would be parameter sharing on the s1 block. But the single setting already has
10,000–20,000 development observations per position to estimate its 34–84 parameters; it does not need
to borrow strength. Against that, unification would impose 320+ structurally missing columns on 22% of
rows — exactly the problem the separation was approved to avoid — and force every single-season row
through a representation whose historical features are undefined for it.

**Retain.** There is no measured benefit to offset a known cost.

## 16. Destination performance — per position, setting and individual target

All 72 position × setting × target cells:

| position | setting | observations | dev, sparsest target | dev players | test, sparsest | inputs | dev per input |
|---|---|---|---|---|---|---|---|
| DEF | multi | 27,337 | 21,763 | 12,365 | 5,574 | 403 | 54 |
| MID | multi | 21,312 | 17,005 | 10,466 | 4,306 | 403 | 42 |
| FWD | multi | 19,798 | 15,837 | 9,344 | 3,956 | 388 | 41 |
| DEF | single | 7,274 | 5,806 | 5,748 | 1,467 | 93 | 62 |
| MID | single | 5,730 | 4,546 | 4,503 | 1,184 | 93 | 49 |
| FWD | single | 5,671 | 4,504 | 4,450 | 1,162 | 90 | 50 |
| GK | multi | 4,364 | 3,454 | 2,080 | 903 | 153 | 23 |
| **GK** | **single** | **1,416** | **1,150** | **1,127** | **266** | **43** | **27** |

| | |
|---|---|
| cells with fewer than 500 observations carrying the target | **0** |
| cells with fewer than 500 **development** observations | **0** |
| cells with fewer than 1,000 development observations | **0** |
| cells with fewer than 2,000 development observations | **6** — all GK single |
| cells whose development **upward** transitions number fewer than 500 | **6** — all GK single |
| cells whose development upward transitions number fewer than 200 | **0** |

Target coverage is essentially complete (99.9%+ in every cell), so unlike market value there is no
horizon-driven attrition. The binding constraint is the **directional** population, per cell, taking the
sparsest target:

| position | setting | dev upward | dev same tier | dev downward |
|---|---|---|---|---|
| DEF | multi | 3,732 | 13,237 | 4,794 |
| MID | multi | 2,991 | 10,102 | 3,912 |
| FWD | multi | 2,825 | 9,255 | 3,757 |
| DEF | single | 1,051 | 3,815 | 940 |
| MID | single | 821 | 2,969 | 756 |
| FWD | single | 841 | 2,820 | 843 |
| GK | multi | 644 | 2,018 | 792 |
| **GK** | **single** | **222** | **735** | **193** |

### Effective population under repeated observations

The Kish effective *n* treats repeated observations of one player as partially redundant. It is a
structural property of the population, not a claim about any model.

**What this number is, and what it is not.** Kish's effective sample size is
`n_eff = (Σ nᵢ)² / Σ nᵢ²`, where `nᵢ` is the number of observations contributing player *i*. It
answers exactly one question: **how many equally-weighted independent units would give the same
variance as this population, if observations of the same player were perfectly correlated and
observations of different players were independent.** Both of those conditions are assumptions, and
neither is true here:

- **Repeated observations of one player are not perfectly correlated.** A defender's 2018 season and
  his 2023 season differ in age, club, league and form. Treating them as one observation is the
  *worst case*, so Kish is a **lower bound** on the information present, not a measurement of it.
- **Observations of different players are not independent either.** Team-mates share a club season, a
  manager and a schedule, and a transfer window couples the two clubs on either side of a move. Kish
  ignores that clustering entirely, which pushes in the opposite direction.
- **It is blind to what is being predicted.** It is computed from the distribution of observations per
  player and nothing else. Two cells with identical Kish can differ completely in how much their
  inputs actually say about their target.
- **It is not a degrees-of-freedom count.** It does not license "n_eff observations per parameter" as
  a sample-size rule; the true effective information for any particular model depends on that model's
  error structure, which Stage 1 cannot know.

It is used here for one narrow and legitimate purpose: **a structural comparison between two
representations of the same underlying data**, where the only thing changing is how many rows one
player contributes. For that comparison the assumptions bear on both sides equally and the ranking it
produces is meaningful. **It should not be quoted as the amount of independent predictive information
in a cell**, and no conclusion in this document rests on its absolute value.

| | observations | players | effective n | as % of observations |
|---|---|---|---|---|
| destination, DEF multi | 27,337 | 15,464 | 11,414 | 41.8% |
| destination, DEF single | 7,274 | 7,199 | **7,125** | **98.0%** |
| destination, GK multi | 4,364 | 2,616 | 1,974 | 45.2% |
| destination, GK single | 1,416 | 1,391 | **1,366** | **96.5%** |
| market value, DEF multi | 76,634 | 23,029 | 15,756 | 20.6% |
| market value, DEF single | 20,546 | 20,546 | **20,546** | **100%** |

This cuts **against** the intuition that the multi setting is the comfortable one. Single-setting
observations are almost one per player, so their effective population is 96–100% of their row count. The
multi setting's row counts are larger but its effective populations are 21–46% of them. On an effective
basis **market value DEF single (20,546) exceeds DEF multi (15,756)**, and GK single destination (1,366)
is closer to GK multi (1,974) than the raw 1,416 against 4,364 suggests.

### Recommendation — destination performance: **retain the separation, with GK flagged**

Every one of the 72 target cells clears 1,000 development observations, target coverage is near-complete
and the single setting's effective population is ~98% of its row count. The separation is affordable.

**The one honest reservation is GK single.** 1,416 observations, 1,150 development, 43 inputs, and
**222 development upward transitions**. The input-to-observation ratio is fine (27:1); the concern is
that any statement about how a single-season goalkeeper's performance changes when he moves up a level
would rest on a few hundred examples. Unifying GK would give 5,780 observations and ~4,600 development —
roughly four times the directional population.

I am **not** recommending that, for three reasons. First, it would mean treating GK differently from the
other three positions, which is a worse inconsistency than a thin cell. Second, 222 upward examples
against 43 inputs is thin but not unusable, and the comparison that actually matters — whether a model
trained on GK single beats one trained on unified GK — is a predictive experiment this stage does not
run. Third, §17 shows the merge stays cheap and fully reversible, so the decision can be taken later on
evidence rather than now on anticipation.

**Retain the approved architecture for both objectives. Carry GK single forward as a named risk**, to be
settled during feature engineering when a held-out comparison can actually be run.

### What this cannot establish

Everything above is population structure. It does **not** establish whether a unified representation
would predict better. That depends on how much the s1-block relationship differs between depth-1 and
depth-2+ players — if it is the same, pooling helps; if it differs, pooling hurts — and that is only
answerable by fitting both and comparing on held-out data. It is the first experiment I would run in
Stage 2, and it is cheap because of §17.

## 17. Section 5 — is unifying still available?

**Yes, and it is cheap.** Measured, not asserted.

| question | answer |
|---|---|
| **Are the raw datasets structurally compatible?** | **Yes, after one rename.** The 16 family × position pairs were compared schema against schema. Each shows 146–153 columns present only in the single dataset — and **every single one of them is the same metric under a different name**: the single datasets name metrics unsuffixed (`Accelerations per 90`) where the multi datasets use `_s1` (`Accelerations per 90_s1`). Checked exhaustively: **152 of 152** single-only columns in destination MID and **146 of 146** in market-value MID have an exact `_s1` counterpart, with **0 unexplained**. Everything else present only in the multi dataset is slot or gap structure (`_s2`–`_s5` blocks, `slot_s2`–`slot_s5`, `g1`–`g4`, `span_years`, `n_gap_years`). **No semantic column is unique to either side.** **One type difference**: `n_gap_years` differs in dtype between the single and multi datasets in 8 of the 16 pairs (all four market_value, all four classification_A) and would need a cast. |
| **Can single observations enter the multi schema without losing information?** | **Yes, with no loss at all.** A depth-1 observation has no earlier qualifying season — the s2–s5 blocks are not missing data, they are *absent by definition of the setting*. Filling them with NA states exactly the truth. Nothing is dropped, aggregated or approximated. |
| **Would the data construction have to be repeated?** | **No.** `s01`–`s09` are grain-independent and already produce everything a unified assembly needs. Only the final assembly changes — and in fact **not even that**: a unified dataset can be produced by a post-hoc merge of the saved parquets (rename, add the missing blocks, concatenate). No source is re-read. |
| **Would the development/test assignment be preserved?** | **Yes, exactly.** The split is a pure function of the split group and the canonical player key. Across all 32 datasets, **121,072 (group, player) pairs carry 0 conflicting assignments.** 40,203 market-value players and 10,000 destination players already appear in both settings and carry the *same* split in each. A merge cannot move one player across the boundary. |
| **Would anything be double-counted?** | **No.** 261,743 market-value `obs_id` values and 92,902 destination `obs_id` values are each fully distinct, with **0 appearing in more than one dataset**. The two settings partition the population. |
| **Is the merge reversible?** | **Exactly.** `n_obs_seasons` is 1 in every single row and 2–5 in every multi row, and `depth` is carried too, so the original partition can be recovered from a unified dataset at any time. |
| **What would need updating?** | `manifests/datasets.csv` (32 → 16 rows, or 32 + 16 if both are kept), `STAGE_01_INPUT_SPECIFICATION.json` (32 → 16 keys, each the union of the pair), `manifests/fingerprints.json`, and the representation accounting in the documentation. The column registry needs no new rules — every column already carries a role, and the renamed `_s1` columns inherit the role their unsuffixed counterparts hold. |
| **Does anything become hard to reverse once feature engineering begins?** | **Partly, and this is the real deadline.** The datasets stay reversible indefinitely. What does not is everything *fitted* on them: a feature-selection result, a MALMAS run, an LLM-Select shortlist or a normalisation statistic computed per cell is valid only for the representation it was computed on, and would have to be redone. The merge stays technically available at any time, but **its cost jumps from hours to a full repetition of feature engineering once selection has run on the 32-cell architecture.** If the unified representation is to be tested at all, the comparison belongs at the *start* of Stage 2, before any selection. |

**Nothing was merged.** The option is intact.

---

# Part IV — The 720-minute counterfactual

**Descriptive only. The approved destination eligibility threshold remains 900 minutes.** The official
datasets were not rebuilt, and no experimental configuration was added to the construction chain.

## 18. How it was computed

The counterfactual must come from the **pre-threshold** population: `s07` drops sub-900 arrivals before
any later rule is applied, so it cannot be recovered from the final datasets. Rather than reimplement
two hundred lines of admission logic and risk a rule drifting,
`investigation/m04_threshold_counterfactual.py` runs the **real `s07` source** with exactly two
substitutions — the threshold literal and the output filenames — asserting that each appears exactly
once before substituting. Every other eligibility, identification, chronology, competition, position and
ordering rule is therefore the approved one *by construction*. The patched copy is preserved for audit
at `investigation/out/_m04_s07_720.py.txt` and deleted from `scripts/` after the run; **every output it
writes lands in `investigation/out/` under an `m04_` name and is read by nothing**. Nothing is written
under `data/`, `scripts/`, `logs/` or `manifests/`, and the 45 fingerprinted artifacts were re-verified
against the manifest afterwards — **0 stale, 0 missing**.

The U9 target rule lives in `s10`, so it is applied identically to both frames here. Tiers are computed
with the same club-level rule `s10` uses, not from `s06`'s representative tier.

## 19. What 720 minutes would add

| | |
|---|---|
| approved 900-minute population | **92,902** (47,375 players) |
| counterfactual 720-minute population | **103,448** (50,340 players) |
| **additional observations** | **+10,546** |
| **percentage increase** | **+11.35%** |
| additional distinct players | 9,564 |
| of those, **new to the population entirely** | **2,965** |
| observations the approved population holds that 720 would not | **0** — a lower threshold can only add |
| additional observations' destination minutes | minimum 720, **median 810** |

## 20. By position and history setting

| position | approved multi | approved single | **+ multi** | **+ single** | increase |
|---|---|---|---|---|---|
| DEF | 27,337 | 7,274 | +2,480 | +707 | **+9.2%** |
| FWD | 19,798 | 5,671 | +2,868 | +870 | **+14.7%** |
| GK | 4,364 | 1,416 | +386 | +147 | **+9.2%** |
| MID | 21,312 | 5,730 | +2,388 | +700 | **+11.4%** |

Forwards gain most (+14.7%) and defenders least (+9.2%) — forwards are substituted more often, so more
of them land in the 720–899 band. Players added: DEF 3,030, FWD 3,465, GK 521, MID 2,916.

## 21. Transfer type

| | approved 900 | additional 720 |
|---|---|---|
| within-season | 2,560 (**2.76%**) | 859 (**8.15%**) |
| cross-season | 90,342 | 9,687 |
| cross-calendar | 7,058 | 1,400 |
| a return to a previous club | 6,981 | 854 |
| evidence | verified 25,836 / corroborated 46,303 / inferred 20,763 | verified 2,718 / corroborated 5,280 / inferred 2,548 |

The additional observations are **three times more likely to be within-season** (8.15% against 2.76%):
a mid-season arrival has fewer games left to reach any threshold, so these sit disproportionately in the
band a lower threshold would admit. Their evidence mix is slightly weaker (25.8% verified against
27.8%).

## 22. Tier distribution

Additional observations, source tier × destination tier:

| src ↓ / dst → | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| **1** | 226 | 64 | 48 | 64 | 13 | 20 | 4 | 3 |
| **2** | 68 | 287 | 64 | 104 | 141 | 82 | 20 | 5 |
| **3** | 58 | 71 | 374 | 100 | 48 | 117 | 95 | 15 |
| **4** | 79 | 99 | 101 | 707 | 162 | 254 | 179 | 35 |
| **5** | 9 | 128 | 55 | 152 | 776 | 139 | 189 | 36 |
| **6** | 20 | 64 | 130 | 270 | 136 | 1,221 | 197 | 116 |
| **7** | 15 | 17 | 82 | 174 | 142 | 197 | 1,184 | 201 |
| **8** | 8 | 4 | 16 | 48 | 17 | 114 | 172 | 810 |

| | upward | same tier | downward |
|---|---|---|---|
| approved 900 | 16,438 (17.7%) | 56,381 (60.7%) | 20,083 (21.6%) |
| **additional 720** | **2,446 (23.2%)** | 5,585 (53.0%) | 2,515 (23.8%) |

The additions are **meaningfully richer in tier changes** — 47.0% change tier against 39.3% in the
approved population, and upward moves are 5.5 points more frequent. The reason is mechanical and worth
stating: a player who moves up a level plays less at first, so more upward movers fall in the 720–899
band. Destination tier is spread across all eight tiers in roughly the approved proportions.

## 23. Target availability among the additional observations

| position | frame | observations | mean targets present | with every target | **with no target** | median destination minutes |
|---|---|---|---|---|---|---|
| DEF | approved 900 | 34,611 | 10.000 | 100.00% | 0 | 1,880 |
| DEF | **additional 720** | 3,187 | 9.999 | **99.94%** | 0 | 808 |
| FWD | approved 900 | 25,469 | 9.997 | 99.96% | 0 | 1,654 |
| FWD | **additional 720** | 3,738 | 9.988 | **99.87%** | 0 | 811 |
| GK | approved 900 | 5,780 | 5.996 | 99.88% | 0 | 2,137 |
| GK | **additional 720** | 533 | 5.994 | **99.81%** | 0 | 811 |
| MID | approved 900 | 27,042 | 10.000 | 100.00% | 0 | 1,754 |
| MID | **additional 720** | 3,088 | 10.000 | **100.00%** | 0 | 809 |

**Target availability is essentially identical** — 99.81–100% of the additional observations carry every
approved target, against 99.88–100% in the approved population. Lowering the threshold would not
introduce observations whose outcome cannot be measured.

Their median destination exposure is **810 minutes against 1,654–2,137** in the approved population, so
every target among them is measured over roughly nine matches rather than twenty. That is the real
trade-off, and it concerns the *measurement precision of the outcome*, not its availability.

## 24. Do the additions reach the sparse populations?

| | |
|---|---|
| position × setting × direction cells below 500 observations at 900 | **2** (GK single upward **271**, downward 231) |
| of those, **still below 500 at 720** | **2** |
| cells below 1,000 at 900 | 6 |
| of those, still below 1,000 at 720 | 3 |
| tier-pair cells empty at 900 | 0 |
| tier-pair cells below 30 observations at 900 | 3 |
| of those, reaching 30 at 720 | **1** |

**No.** The additions are distributed in almost exactly the same proportions as the existing population,
so they scale every cell by roughly 8–21% and change no cell's character. GK single — the one genuinely
thin population identified in Parts II and III — would go from **271 upward to 299** and from 231
downward to **254**. **Both remain below 500.**

## 25. Assessment of the counterfactual

A 720-minute threshold would add **10,546 observations (+11.35%)** and **2,965 new players**, with
essentially unchanged target availability and a slightly better representation of tier changes and
within-season moves.

Against that: the additional observations' outcomes are measured over **roughly half the destination
exposure** (median 810 against ~1,750 minutes), their transfer evidence is marginally weaker, and —
decisively for the question the brief asks — **they do not fix anything.** They populate no empty cell,
they lift neither sparse GK single cell over 500, and they lift only one of the three thinnest tier-pair
cells over 30. The gain is a uniform 11% scaling of a population that is already adequately sized
everywhere except one cell that 720 minutes does not rescue either.

**No change is recommended, and none was made.** The approved threshold remains 900 minutes. This part
is informational, as instructed.

---

# Part V — The 32 datasets, as Stage 2 will find them

Produced by `validation/v04_dataset_inspection.py`, which reads the **parquet files** and treats the
manifests, registry, specification and this document only as the expectation to test against. Where a
document and a file disagreed, the file won. Full output: `validation/v04_dataset_inspection.out`;
machine-readable: `validation/out/v04_{inventory,targets,input_blocks,missingness,checks}.csv`.

**41 checks, 41 pass, 0 fail.** Nothing was rebuilt and no dataset was modified.

## 26. The inventory

`class A`/`class B` = the two career classification versions; `destination` = destination performance.
*structural* and *genuine* are the two kinds of metric missingness, defined in §30.

| objective | pos | setting | obs | players | dev | test | cols | targets | raw inputs | context | structure | structural | genuine |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| class A | DEF | multi | 2,417 | 837 | 1,981 | 436 | 809 | 1 | 400 | 0 | 387 | 33.2% | 0.81% |
| class A | DEF | single | 795 | 795 | 653 | 142 | 193 | 1 | 82 | 0 | 94 | 0.0% | 1.32% |
| class A | FWD | multi | 1,504 | 578 | 1,227 | 277 | 779 | 1 | 385 | 0 | 372 | 33.4% | 0.73% |
| class A | FWD | single | 490 | 490 | 398 | 92 | 187 | 1 | 79 | 0 | 91 | 0.0% | 1.21% |
| class A | GK | multi | 405 | 135 | 330 | 75 | 309 | 1 | 150 | 0 | 137 | 33.3% | 0.04% |
| class A | GK | single | 135 | 135 | 110 | 25 | 93 | 1 | 32 | 0 | 44 | 0.0% | 0.07% |
| class A | MID | multi | 1,977 | 750 | 1,604 | 373 | 809 | 1 | 400 | 0 | 387 | 33.5% | 0.12% |
| class A | MID | single | 681 | 681 | 553 | 128 | 193 | 1 | 82 | 0 | 94 | 0.0% | 0.21% |
| class B | DEF | multi | 2,293 | 1,116 | 1,880 | 413 | 806 | 2 | 400 | 0 | 382 | 42.6% | 0.68% |
| class B | DEF | single | 1,431 | 1,431 | 1,154 | 277 | 184 | 2 | 82 | 0 | 83 | 0.0% | 1.34% |
| class B | FWD | multi | 1,444 | 750 | 1,172 | 272 | 776 | 2 | 385 | 0 | 367 | 42.4% | 0.63% |
| class B | FWD | single | 912 | 912 | 733 | 179 | 178 | 2 | 79 | 0 | 80 | 0.0% | 1.28% |
| class B | GK | multi | 395 | 194 | 319 | 76 | 306 | 2 | 150 | 0 | 132 | 43.1% | 0.03% |
| class B | GK | single | 255 | 255 | 211 | 44 | 84 | 2 | 32 | 0 | 33 | 0.0% | 0.06% |
| class B | MID | multi | 1,826 | 925 | 1,480 | 346 | 806 | 2 | 400 | 0 | 382 | 42.5% | 0.11% |
| class B | MID | single | 1,156 | 1,156 | 938 | 218 | 184 | 2 | 82 | 0 | 83 | 0.0% | 0.23% |
| **destination** | DEF | multi | **27,337** | 15,464 | 21,763 | 5,574 | 940 | 10 | 403 | 27 | 373 | 26.5% | 1.21% |
| **destination** | DEF | single | **7,274** | 7,199 | 5,807 | 1,467 | 322 | 10 | 93 | 27 | 78 | 0.0% | 2.33% |
| **destination** | FWD | multi | **19,798** | 11,637 | 15,842 | 3,956 | 910 | 10 | 388 | 27 | 358 | 27.5% | 1.10% |
| **destination** | FWD | single | **5,671** | 5,604 | 4,507 | 1,164 | 316 | 10 | 90 | 27 | 75 | 0.0% | 2.99% |
| **destination** | GK | multi | **4,364** | 2,616 | 3,461 | 903 | 432 | 6 | 153 | 27 | 123 | 28.5% | 0.15% |
| **destination** | GK | single | **1,416** | 1,391 | 1,150 | 266 | 214 | 6 | 43 | 27 | 28 | 0.0% | 0.46% |
| **destination** | MID | multi | **21,312** | 13,105 | 17,006 | 4,306 | 940 | 10 | 403 | 27 | 373 | 26.3% | 0.37% |
| **destination** | MID | single | **5,730** | 5,677 | 4,546 | 1,184 | 322 | 10 | 93 | 27 | 78 | 0.0% | 1.54% |
| market value | DEF | multi | 76,634 | 23,029 | 61,241 | 15,393 | 819 | 6 | 404 | 0 | 373 | 24.7% | 1.07% |
| market value | DEF | single | 20,546 | 20,546 | 16,420 | 4,126 | 197 | 6 | 84 | 0 | 81 | 0.0% | 1.76% |
| market value | FWD | multi | 50,426 | 18,394 | 40,442 | 9,984 | 789 | 6 | 389 | 0 | 358 | 26.1% | 0.94% |
| market value | FWD | single | 15,294 | 15,294 | 12,249 | 3,045 | 191 | 6 | 81 | 0 | 78 | 0.0% | 1.69% |
| market value | GK | multi | 15,432 | 4,638 | 12,264 | 3,168 | 319 | 6 | 154 | 0 | 123 | 27.3% | 0.07% |
| market value | GK | single | 4,978 | 4,978 | 3,993 | 985 | 97 | 6 | 34 | 0 | 31 | 0.0% | 0.12% |
| market value | MID | multi | 61,194 | 21,530 | 49,067 | 12,127 | 819 | 6 | 404 | 0 | 373 | 24.9% | 0.23% |
| market value | MID | single | 17,239 | 17,239 | 13,815 | 3,424 | 197 | 6 | 84 | 0 | 81 | 0.0% | 0.53% |

Totals: 372,761 rows; 14,520 column occurrences; 32 of 32 manifest row counts matched; every
identifier unique inside its dataset.

## 27. Unit of observation, identifier and depth

| objective | unit of observation | unique identifier | historical depth |
|---|---|---|---|
| `classification_A` | **player × input depth** | `pid` + `depth` (`obs_id` also present) | single = depth 1; multi = depths 2, 3, 5 |
| `classification_B` | **player × input depth** | `pid` + `depth` (`obs_id` also present) | single = depth 1; multi = depths 2, 3, 5 |
| `market_value` | **player-season valuation anchor** | `pid` + `season` (`obs_id` = `MV_<pid>_<season>`) | `n_obs_seasons`: single = 1; multi = 2–5 |
| `destination_performance` | **one arrival: player × source season × destination club** | `obs_id` | `n_obs_seasons`: single = 1; multi = 2–5 |

The two classification families have **different structures**, and each was checked against its own
definition rather than a shared template:

- **A** carries a per-observation `cutoff_season` on the frozen eight-league universe — single 2015–2020,
  multi 2016–2024. The single setting cuts off no later than the multi setting, because a one-season
  history reaches a verdict earlier.
- **B** carries a sliding qualifying window: `version` (always `'B'`), `route`, `n_qual_seasons` (4–11),
  `window_first` / `window_last` / `window_len` (3–5). **175** distinct routes are recorded.
- A's 2,101 players are **a strict subset** of B's 3,754 — A is the control nested inside B's wider
  population, which is what its narrower population requirement implies. All 2,101 shared players keep
  the same side of the split in both versions.

Market value and destination performance have **no `obs_id` overlap whatsoever**: 261,743 and 92,902
identifiers, 0 in common.

## 28. What the freeze pass corrected

**Two genuine defects in the column registry**, both of which would have reached Stage 2 as wrong
metadata and neither of which required touching a dataset:

| defect | what it was | effect if unfixed | fix |
|---|---|---|---|
| **`dst_order_source` filed as a prediction target** | a blanket `col.startswith('dst_')` rule in `i15` labelled this **provenance string** (`'transfermarkt_date'`, `'continuity'`, `'minutes_fallback'`, …) a destination performance outcome. Its source-side twin `src_order_source` was always `validation_provenance`. | Stage 2 would have read **44** destination targets instead of the approved **36**, one of them a categorical string about our own records | classified as `validation_provenance`, matching its twin. The blanket rule now returns `UNCLASSIFIED` for anything unrecognised rather than guessing "target" |
| **`avail_y_*` filed as historical structure** | the availability regex put *"is this observation's **target** measurable"* next to *"is this past input available"* | these indicators sit in the "historical structure and availability" category that Stage 2 is told it may use. They are target-side information | reclassified as `target_availability`, and that role moved from the "historical structure" category to "actual prediction targets" |

**One clarification that changes what Stage 2 is allowed to read** — §1 of the freeze brief asked
whether known destination context will be available for feature engineering despite being classified
separately. **It will, and the specification now says so explicitly.** The flag
`in_predictive_allow_list` only ever marked **one** role: the approved raw professional, economic and
demographic block. It was being read as "everything feature engineering may use", which it never was —
it excluded the known destination context and the historical structure, both known at prediction time
and both legitimately needed. Predicting how a player performs at his new club while forbidden to know
*which club, which league or which tier* would be absurd. A second column,
`available_to_feature_engineering`, now records availability in its own right:

| role | available? | why |
|---|---|---|
| `predictive_input` | **yes** | the approved raw metrics, economics and demographics |
| `known_destination_context` | **yes** | the transfer's known facts: destination club, league, tier, level, timing |
| `history_structure` | **yes** | slot pointers, gap structure, availability of **past inputs** |
| `target`, `target_availability` | no | the objective, and whether the objective exists |
| `prediction_time_unverified` | no | valuations that post-date the prediction moment |
| `destination_side_not_input` | no | destination-side duplicates of source fields |
| `population_eligibility` | no | decided admission; not evidence about the player |
| `validation_provenance` | no | grades **our records**, not the football |
| `identifier` | no | names the row |

`STAGE_01_INPUT_SPECIFICATION.json` now carries, per cell, `predictive_inputs`,
`known_context_inputs`, `history_structure_inputs`, their union
`available_to_feature_engineering`, and `withheld` grouped by reason — so Stage 2 reads one file and
needs no judgement call. The old top-level shape (cell → predictive input list) is preserved for the
readers that already expect it.

**Four figures in this document were wrong** and are corrected where they appeared:

| § | was | is | why it was wrong |
|---|---|---|---|
| [15](#15-market-value--per-position-setting-and-horizon) | minimum market-value ratio **69:1** | **43:1** (GK multi, y_3: 6,606 dev obs / 154 inputs) | the smallest *absolute* population was quoted as the worst *ratio*; GK single also has the fewest inputs |
| [13](#13-is-there-enough-to-learn-performance-change-across-environments) | **15,488** players moved in both directions | **5,918** moved in both; 15,488 is players in **more than one of three direction categories** | `direction.nunique() > 1` counts *upward + same-tier* and *downward + same-tier* too. The figure exceeded the 14,082 upward movers, which was impossible on its face |
| [24](#24-do-the-additions-reach-the-sparse-populations) | GK single upward **261**, rising to 289 | **271**, rising to **299** | a transcription error against §9, which had it right |
| [3.2](#32a-the-chronology-correction-measured-pair-by-pair) | **−5,175** transfers corrected away | **superseded**: 18,825 removed and 10,526 recovered, each individually identified | −5,175 was an arithmetic residual presented beside two measured figures |

**One presentational limitation** the brief asked to be stated: the Kish effective *n* is now
documented with its assumptions and its limits in [§16](#effective-population-under-repeated-observations).
It is a **lower bound** under a worst-case correlation assumption, blind to clustering between players
and to what is being predicted, and **not** a degrees-of-freedom count. It is used only to compare two
representations of the same data, and no conclusion rests on its absolute value.

## 29. What each dataset's columns are

Column counts are per dataset and vary by position, so ranges are given across the 32.

| block | what it holds | per dataset |
|---|---|---|
| **approved professional metrics** | the position's approved set, suffixed `_s1`…`_s5` in the multi setting and unsuffixed in the single setting | 21–355 |
| **availability indicators** | one `avail_` per metric column, stating whether that **past** value was observed | 21–355 |
| **historical slots and gap structure** | `slot_s1`…`slot_s5` (which season fills each slot), `slot_rs1`…`rs5`, `g1`–`g4`, `span_years`, `n_gap_years`, `n_obs_seasons` | 7–32 |
| **economic information** | `mv_pre_transfer_eur` / `_date` / `_lag_days` / `_source` and `ctx_mv_*` in the destination family; `mv_end_eur` / `mv_start_eur` (prediction-time anchors) in the other three | 2–12 |
| **demographic information** | `age`, `age_s`, `height`, `weight`, `foot`, `birth_country`, `passport_country`, `ctx_age_at_transfer` | 6–12 |
| **competitive and club context, known at prediction time** | destination performance only: `ctx_dst_club`, `ctx_dst_competition`, `ctx_dst_tier`, `ctx_dst_tier_best`, `ctx_dst_club_level`, `ctx_dst_season_format`, `ctx_src_competition`, `ctx_src_tier`, `ctx_tier_change`, `ctx_within_season`, `ctx_cross_calendar`, `ctx_is_return`, `ctx_same_club_family`, the destination window and arrival dates, `transfer_cutoff`, `start_gap_days` | **27** |
| **competitive and club context, source side** | `tier`, `tier_best`, `fmt`, `n_comps`, `level`, and their `_s` forms | 3–18 |

The approved sets themselves: **GK 21, DEF 71, MID 71, FWD 68**, 81 distinct metric names, read from
`measurement/revision9/p04_sets.json`. **Every dataset carries its position's complete set, and not one
carries a metric belonging to another position's set.**

The destination targets, which are the approved metrics re-measured at the destination club:

| pos | targets |
|---|---|
| **GK (6)** | Accurate passes %, Conceded goals per 90, Exits per 90, Forward passes per 90, Passes per 90, Shots against per 90 |
| **DEF (10)** | Accurate passes %, Aerial duels per 90, Aerial duels won %, Defensive duels per 90, Defensive duels won %, Forward passes per 90, Interceptions per 90, Passes per 90, Progressive passes per 90, Sliding tackles per 90 |
| **MID (10)** | Accurate passes %, Defensive duels per 90, Defensive duels won %, Duels won %, Interceptions per 90, Key passes per 90, Passes per 90, Progressive passes per 90, Progressive runs per 90, Smart passes per 90 |
| **FWD (10)** | Dribbles per 90, Goals per 90, Key passes per 90, Offensive duels per 90, Offensive duels won %, Progressive runs per 90, Shots per 90, Touches in box per 90, xA per 90, xG per 90 |

36 targets across the four positions, 25 distinct names. Coverage on the saved rows is
**99.84–100.00%**, because U9 removed the only observations that had none.

Market value carries **three modelling targets** — `y_1`, `y_2`, `y_3`, the log valuation ratios at one,
two and three years — plus the three raw future valuations `mv_t1_eur`, `mv_t2_eur`, `mv_t3_eur` they
derive from, which are classified as targets and appear in no allow-list. The three horizons are
attached **independently**: every market-value dataset shows **7 distinct presence patterns** across
the three, which is what independent attachment produces and what a single joint availability rule
could not.

## 30. Structural missingness versus genuinely unavailable information

Two different things were separated, cell by cell, over 97.6 million metric cells:

- **Structural** — the season slot does not exist for that observation. A player with three observed
  seasons has nothing in slots 4 and 5. Nothing is missing from the *source*; the representation simply
  has more slots than his history has seasons.
- **Genuinely unavailable** — the slot exists and the source never reported that metric.

| setting | structural | genuinely unavailable |
|---|---|---|
| **multi** | **24.7% – 43.1%** | **0.03% – 1.21%** |
| **single** | **0.00%**, in every one of the 16 datasets | **0.06% – 2.99%** |

This is the clearest single statement of what the separation does. **The single setting has no
structural missingness at all** — by construction, since it has one season and one slot — while the
multi setting carries a quarter to nearly half of its metric cells as structurally absent. Genuine
unavailability is small everywhere and never exceeds **3%**. The highest structural share is
`classification_B GK multi` at 43.1%; the lowest genuine share is the same dataset at 0.03%.

## 31. What Stage 2 may read, and what it may not

Four checks, all passing, state the leakage guarantee over the **whole** feature-engineering-available
set rather than the narrower allow-list:

| check | result |
|---|---|
| withheld-role columns nevertheless marked available | **0** |
| target or target-availability columns reachable, per cell | **0** |
| valuations post-dating the prediction moment reachable, per cell | **0** |
| destination exposure columns (`dst_minutes`, `dst_matches`, `minutes_d`, …) reachable | **0** |

One subtlety worth recording, because a name-level check gets it wrong: **`mv_end_eur` and
`mv_start_eur` carry different roles in different families, correctly.** In market value and both
classification families they are the **prediction-time anchor** and are available; in destination
performance the same names denote a valuation that **post-dates the transfer** and are withheld. The
guarantee is therefore asserted per `(family, position, setting, column)`, not per column name. A
name-level assertion reported twelve false leaks before being corrected.

Development/test isolation holds at every level asked about:

| level | result |
|---|---|
| across datasets within a split group | **0 conflicts** over 123,173 (family, player) assignments — 121,072 by the split's own grouping, which treats the two classification versions as one group |
| across the three market-value **horizons** | **0** players on both sides for any of `y_1`, `y_2`, `y_3` |
| across the two classification **versions** | **0** disagreements over all 2,101 shared players |
| across the two **settings** of one family | **0** violations |

---

# 32. Stage 1 status

**Stage 1 is complete and frozen.** Every decision in the brief has been applied and verified; no
decision remains outstanding.

| | |
|---|---|
| datasets | 32, 372,761 rows, 200.2 MB, all fingerprinted and reproducing |
| destination performance | **92,902** observations, 47,375 players — the expected figure, confirmed |
| classification A / B, market value | **unchanged**, as required |
| validation | **233 checks pass, 0 fail** (v01 41, v02 114, v03 37, v04 41) |
| open decisions | **none** |
| genuine defects outstanding | **none** |
| all 32 datasets ready for feature engineering | **yes** |

**No dataset was rebuilt or modified in the freeze pass.** The two registry defects in §28 were defects
in *metadata about* the datasets, not in the datasets, and were fixed by correcting the classifier and
regenerating the registry and specification. The four documentation errors were corrected in place.

### The frozen decisions

| | |
|---|---|
| destination eligibility threshold | **900 minutes** — retained |
| single-season / multi-season separation | **retained for all four objectives** |
| career classification versions | **both, at all four input depths** (1, 2, 3, 5) |
| architecture | **32 datasets**, player-grouped 80/20 development/test |

### Genuine limitations, recorded without remedy

1. **GK single is the one thin population** — 1,416 observations, 1,150 development, 43 inputs, **222
   development upward transitions** (§16). It is thin, it is named, and **no exclusion, alternative
   representation or balancing was introduced to disguise it.** Whether it is thin enough to matter is a
   predictive question, answerable with a held-out comparison during feature engineering.
2. **The worst market-value observation-to-input ratio is 43:1** (GK multi, y_3) — comfortable, but the
   figure previously reported as the minimum was wrong, and 43:1 is the true floor (§15, §28).
3. **Within-player directional comparison rests on 5,918 players**, not the 15,488 previously reported
   (§13, §28). 24,708 players are observed changing tier at least once, but only 5,918 are observed
   moving in **both** directions.
4. **88.5% of same-tier moves stay inside one league** (§10). A model conditioning only on tier change
   sees "no change" for 53.7% of the population, most of which *is* a change of club environment.
5. **2015 is a boundary season**, not a sample: 252 observations, 48.4% upward against 16.4–18.8%
   everywhere else (§11).
6. **Genuine metric unavailability reaches 2.99%** in destination FWD single (§30). Everywhere else it
   is below 2.4%, and the multi setting additionally carries 24.7–43.1% structural absence, which is a
   property of the representation and not a gap in the source.

### Two matters carried forward as named risks, not open decisions

1. **GK single**, as above (§16).
2. **The unified-representation comparison**, if it is to be run at all, belongs at the **start** of
   Stage 2, before any feature selection: the merge is cheap and exactly reversible today, but its cost
   rises to a full repetition of feature engineering once selection has run on the 32-cell architecture
   (§17).

## 33. Artifacts

| path | what it is |
|---|---|
| `scripts/s01`–`s11` | the construction chain |
| `scripts/clublib.py` | the conservative club-identity matcher |
| `data/<family>/<POS>_<setting>.parquet` | the 32 datasets |
| `STAGE_01_COLUMN_REGISTRY.csv` | every column's role, its allow-list flag, **its `available_to_feature_engineering` flag** and its brief category |
| `STAGE_01_INPUT_SPECIFICATION.json` | **what Stage 2 reads**: per cell, `predictive_inputs`, `known_context_inputs`, `history_structure_inputs`, their union `available_to_feature_engineering`, and `withheld` grouped by reason |
| `STAGE_01_PLI_POSITION_RESOLUTION_NOTE.md` | **U8** — the position-resolution difference, documented |
| `manifests/datasets.csv`, `fingerprints.json`, `split_by_dataset.csv` | the inventory |
| `reference/split_assignment.csv` | the player-grouped development/test assignment |
| `validation/v01_validate.py`, `v02_validate_corrections.py`, `v03_source_level.py` | the three construction suites and their `.out` files |
| **`validation/v04_dataset_inspection.py`** | **Part V** — the closing inspection of all 32 saved datasets, read from the files |
| `validation/out/v04_*.csv` | the inventory, targets, input blocks, missingness and checks, machine-readable |
| `investigation/k01`–`k07` | the corrections-round investigations (metric scope, internal moves, ordering, economics, reconciliation, PLI) |
| `investigation/m01_tier_representation.py` | **Part II** — competitive-level representation |
| `investigation/m02_setting_sufficiency.py` | **Part III** — setting sufficiency and merge feasibility |
| `investigation/m04_threshold_counterfactual.py` | **Part IV** — the 720-minute counterfactual |
| **`investigation/m05_chronology_decomposition.py`** | **§3.2a** — the chronology correction measured pair by pair, replacing the −5,175 residual |
| `investigation/out/` | every supporting table referenced in this document |

Stage 2, classical feature construction, MALMAS, LLM-Select, statistical feature selection, model
training and paid API experiments have not been begun.
