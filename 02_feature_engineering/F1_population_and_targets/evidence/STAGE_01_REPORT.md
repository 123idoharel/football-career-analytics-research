# Stage 1 — Construction and Validation of the Research Data Infrastructure

**Presented for approval. 2026-12-18.**

> **This is the original construction report. For the final Stage 1 state read
> [`STAGE_01_FINAL_STATUS.md`](STAGE_01_FINAL_STATUS.md) (19 December 2026).** Every question §F raises
> has since been answered, and three later rounds of approved corrections changed the
> destination-performance population to **92,902 observations and 47,375 players**. §A–§E describe the
> construction chain as it still stands, except where
> [`STAGE_01_APPROVED_CORRECTIONS.md`](STAGE_01_APPROVED_CORRECTIONS.md) Parts 1 and 11 amend it; the
> destination figures in §B, §C.4, §C.5 and §D are intermediate counts. The classification and
> market-value figures are unchanged and remain correct.

The 32 approved raw datasets are built, saved as Parquet and validated. All four objective families
reconcile against their published reference populations; two reproduce them exactly. **Three questions
that the approved methodology does not settle affect the destination-performance datasets, and those
eight datasets are therefore presented as constructed and validated but not final** (§F).

Scope held: this stage constructed data. No classical feature, MALMAS run, LLM-Select process, feature
selection, model training or paid API call took place, and no trend, historical mean, volatility,
development indicator, ability block, normalisation or imputation appears in any saved dataset.

---

## A. Sources and construction

### A.1 Where every category of information came from

| category | source | how it was used |
|---|---|---|
| professional performance | `Combined Data_2026-09-01/` — 1,290 exports inside the 131 approved competitions, 1,771 within the season range across all competitions | read directly; **no engineered vector, operational representation or previously generated modelling dataset was reused** |
| competition scope and tier | `professional_level/HANDOVER_SAGI/reference/leagues.csv`, `tiers/league_tiers.csv` | the 131-competition filter, applied **before** any aggregation |
| youth register | `tiers/youth_tiers.csv` (52 competitions) | excluded from the club history that defines a transition |
| season windows | `HANDOVER_SAGI/reference/season_windows.csv` | start and end dates, keyed on the **file** (see §F.2) |
| identity | tm_id inside the exports, plus `HANDOVER_SAGI/reference/identity_exceptions.csv` (377 REMAP, 218 EXCLUDE) | `TM<tm_id>` where a tm_id exists, else `WY<wyscout_id>`; **no new adjudication was created** |
| market valuations | `mv_end_eur` / `mv_end_date` inside the exports | the approved season-end valuation; the §4.3 duplicate rule applied identically to anchors and targets |
| transfers | `Values_Transfers_Injuries/transfers.csv` — 1,147,966 rows | within-season dating and transfer-evidence corroboration |
| Version A population and labels | `research/career_population_scope_audit/data/verify_q1_player_level.csv` | the frozen 2,101 players, used as both population and label |
| the classification mechanism | `career_population_scope_audit/scripts/classlib.py`, `VERIFY_Q1.py`, `g0_evidence_substrate.py` and the five retained state pickles | **re-run, not re-invented** — see §A.3 |

Existing scripts were reused only where the brief permits it, and each was verified before use:
`p01_pop.py` and `p03_panel.py` for the population and the approved aggregation,
`build_pre_model_raw_datasets.py` for Version A's frozen constants, and the classification chain above.
No original source, preliminary artifact, handover package or methodology document was modified.

### A.2 What was preserved

The chain keeps the original player, club, competition, season and spell information at every step.
Out-of-scope competitions are filtered before aggregation. Multiple clubs and multiple competitions
within one season stay distinct — 38,948 in-scope player-seasons hold more than one club spell, and
every one of them survives as separate spells. Pre-transfer and post-transfer performance are never
combined: the destination objective reads the **source spell**, which is already truncated at the
transfer, and takes its labels from the **destination spell**. The professional metrics keep their
original values and units; the supporting quantities needed to verify an aggregation (minutes,
matches, spell counts, competition counts) travel with them.

The approved aggregation of §7.8 is applied verbatim wherever a grain is consolidated: accumulators
summed, per-90 rates weighted by the minutes of the spells that carry a value, average lengths
weighted by volume, percentages rebuilt from numerator and denominator and never averaged.

### A.3 The classification mechanism was re-run, and the re-run was proved

The approved classification machinery is reused through one change only — the outcome window:

```
Version A      window = ys[5:10]   (RS6-RS10, fixed)        eligibility  len(ys) >= 6
Version B at H window = ys[H:H+5]  (the five-season cap)    eligibility  len(ys) >= H + 3
```

where `ys` is the player's ordered qualifying seasons in the frozen eight-league universe. Running
Version A through the same code is the control, and it reproduces the frozen result **exactly**:

| | observed | frozen |
|---|---|---|
| eligible population | **2,101** | 2,101 |
| Superstar / Elite / Regular | **74 / 374 / 1,653** | 74 / 374 / 1,653 |
| player-by-player agreement with the frozen label file | **2,101 / 2,101** | — |

That control also settles a bookkeeping question: see §F.1.

---

## B. The 32 datasets

381,228 observations over 201.4 MB, plus 295.6 MB of shared intermediate layers. Full inventory with
byte sizes and SHA-256 in `manifests/datasets.csv`; per-dataset split detail in
`manifests/split_by_dataset.csv`.

Metric-block widths are exactly as specified: **21 / 71 / 71 / 68** columns in a single-season
representation and **105 / 355 / 355 / 340** across the five slots in a multi-season one, each metric
carrying its own `avail_` indicator.

### classification_A  (target: `final_class`, identical across depths)

| position | setting | observations | players | columns | test share |
|---|---|---|---|---|---|
| GK | single | 135 | 135 | 92 | 0.185 |
| GK | multi | 405 | 135 | 308 | 0.185 |
| DEF | single | 795 | 795 | 192 | 0.179 |
| DEF | multi | 2,417 | 837 | 808 | 0.180 |
| MID | single | 681 | 681 | 192 | 0.188 |
| MID | multi | 1,977 | 750 | 808 | 0.189 |
| FWD | single | 490 | 490 | 186 | 0.188 |
| FWD | multi | 1,504 | 578 | 778 | 0.184 |

### classification_B  (target: `final_class`, re-derived per depth)

| position | setting | observations | players | columns | test share |
|---|---|---|---|---|---|
| GK | single | 255 | 255 | 83 | 0.172 |
| GK | multi | 395 | 194 | 305 | 0.192 |
| DEF | single | 1,431 | 1,431 | 183 | 0.194 |
| DEF | multi | 2,293 | 1,116 | 805 | 0.180 |
| MID | single | 1,156 | 1,156 | 183 | 0.189 |
| MID | multi | 1,826 | 925 | 805 | 0.190 |
| FWD | single | 912 | 912 | 177 | 0.196 |
| FWD | multi | 1,444 | 750 | 775 | 0.188 |

### market_value  (targets: `y_1`, `y_2`, `y_3` — one dataset per cell, never per horizon)

| position | setting | observations | players | columns | test share |
|---|---|---|---|---|---|
| GK | single | 4,975 | 4,975 | 96 | 0.198 |
| GK | multi | 15,447 | 4,643 | 318 | 0.205 |
| DEF | single | 20,551 | 20,551 | 196 | 0.201 |
| DEF | multi | 76,670 | 23,042 | 818 | 0.201 |
| MID | single | 17,238 | 17,238 | 196 | 0.199 |
| MID | multi | 61,215 | 21,536 | 818 | 0.198 |
| FWD | single | 15,288 | 15,288 | 190 | 0.199 |
| FWD | multi | 50,444 | 18,399 | 788 | 0.198 |

### destination_performance  (targets: the 36 positional metrics — one dataset per cell, never per target)

| position | setting | observations | players | columns | test share | targets |
|---|---|---|---|---|---|---|
| GK | single | 1,476 | 1,463 | 150 | 0.188 | 6 |
| GK | multi | 4,599 | 2,699 | 368 | 0.203 | 6 |
| DEF | single | 8,049 | 8,002 | 258 | 0.199 | 10 |
| DEF | multi | 29,795 | 16,056 | 876 | 0.202 | 10 |
| MID | single | 6,278 | 6,237 | 258 | 0.209 | 10 |
| MID | multi | 23,712 | 13,807 | 876 | 0.202 | 10 |
| FWD | single | 6,100 | 6,043 | 252 | 0.199 | 10 |
| FWD | multi | 21,275 | 11,865 | 846 | 0.198 | 10 |

**The single-season goalkeeper destination dataset is retained**, as approved, and its population is
indeed the smallest of the 32 at 1,476 observations over 1,463 players — 1.5% of the objective.

---

## C. Population analysis

### C.1 The shared foundation — reproduced exactly

| | observed | published |
|---|---|---|
| in-scope spells | **629,633** | 629,633 |
| eligible player-seasons | **427,558** | 427,558 |
| eligible players | **111,935** | 111,935 |
| by position | **DEF 160,806 · MID 125,738 · FWD 107,232 · GK 33,782** | identical |

Every gate checkpoint of the published ladder is reproduced, with one documented arithmetic slip of a
single duplicate spell (2,013 observed against 2,012 published).

### C.2 Market value

| step | observed | published | difference |
|---|---|---|---|
| resolved valuation cells, all competitions | 471,138 | 471,472 | −334 (−0.07%) |
| anchors | 331,707 | 329,443 | +2,264 (+0.69%) |
| anchor players | 84,786 | 84,531 | +255 |
| +1y observations | 241,366 | 240,019 | +1,347 (+0.56%) |
| +2y observations | 191,346 | 190,232 | +1,114 (+0.59%) |
| +3y observations | 149,882 | 148,987 | +895 (+0.60%) |

The three horizons are attached independently, as approved: 69,879 anchors carry no eligible target and
are excluded, 14,643 observations have a +3y target but no +1y target, and no earlier valuation is ever
promoted into a later horizon. The differences are uniform in direction and size and are consistent
with the identity re-keying residue recorded in §16 of the methodology. 1,564 anchors take their
resolved valuation from a competition outside the common scope, which the §4.3 rule permits because it
selects on minutes, not on scope.

### C.3 Classification

| | Version A | Version B RS1 | RS1-2 | RS1-3 | RS1-5 |
|---|---|---|---|---|---|
| eligible | **2,101** ✓ | **3,755** ✓ | **2,826** ✓ | **2,101** ✓ | **1,031** ✓ |
| Superstar | **74** ✓ | **120** ✓ | **118** ✓ | **103** ✓ | **69** ✓ |
| Elite | **374** ✓ | 817 (814) | 678 (672) | 541 (533) | 288 (286) |
| Regular | **1,653** ✓ | 2,818 (2,821) | 2,030 (2,036) | 1,457 (1,465) | 674 (676) |

Every population, every Superstar count, Version A's full class distribution and Version B's RS1
positional distribution (GK 255 · DEF 1,455 · MID 1,161 · FWD 884) reproduce exactly. Version B's Elite
counts sit 0.4%–1.5% above the published figures; the residual is quantified in §F.8.

Version A's per-depth positional counts reproduce exactly at all four depths — 795/681/490,
804/664/498, 801/658/507 and 812/655/499, with GK 135 throughout.

### C.4 Destination performance

| step | observed | published |
|---|---|---|
| senior player-seasons | 755,345 | 758,622 (−0.43%) |
| distinct-club transitions | 325,720 | — |
| after the ≥900-minute destination condition | 174,581 | — |
| both competitions in the common scope | 138,144 | 113,744 |
| **gap ≤ 1, reading B, eligible source season** | **109,174** | **105,855** (+3.1%) |
| **gap ≤ 1, reading A, eligible source season — what was built** | **101,284** | 105,855 (−4.3%) |

The gap-1 bucket reproduces the published figure **exactly at 110,448** before the source-eligibility
step, and §3.2's corroboration gradient reproduces as claimed — the exact-pair rate collapses from
28.4% at gap 1 to 4.3% at gap 5+, a 6.6-fold fall against the stated sevenfold. The population-level
differences are explained in §F.3 to §F.6.

### C.5 Historical depth and the two settings

| objective | single-season | multi-season | single-season share |
|---|---|---|---|
| classification A | 2,101 | 6,303 | 25.0% |
| classification B | 3,754 | 5,958 | 38.7% |
| market value | 58,052 | 203,776 | 22.2% |
| destination performance | 21,903 | 79,381 | 21.6% |

---

## D. Schemas and representative observations

### D.1 Which season fills which slot

`s1` is always the newest observed qualifying season of the input window and `s5` the oldest; an
unobserved slot is **empty**, never zero and never fabricated.

| objective | slot s1 | slots s2..s5 | prediction cutoff |
|---|---|---|---|
| classification A/B | research season H of the input window | RS H−1 down to RS H−4 | end of RS1 / RS2 / RS3 / RS5 by depth |
| market value | the anchor season Y | the preceding qualifying seasons | end of season Y |
| destination performance | the **source spell** | the preceding qualifying player-seasons | end of the source season, or the transfer itself |

The destination multi-season datasets therefore mix two grains deliberately: `s1` is a club spell
because §3.4 truncates source performance at the transfer and the spell *is* that truncation, while
`s2..s5` are player-seasons. This is recorded in `manifests/datasets.csv` and is flagged in §F.7.

### D.2 Column families

Every dataset carries, besides its metric block and `avail_` indicators:

* keys — `obs_id`, `pid`, `wy`, `tm_id`, the objective's own keys, `split`
* depth structure — `slot_*`, `n_obs_seasons`, `span_years`, `n_gap_years`, `g1`..`g4` (multi-season only)
* exposure — `minutes`, `matches`, `n_rows`, `n_comps`, per slot
* context — `comp`, `tier`, `tier_best`, `club`, per slot
* age and physique — `age` per slot; `height`, `weight`, `foot`, `birth_country`, `passport_country`
* economic — `mv_end_eur`, `mv_start_eur` per slot; for market value also `mv_anchor_eur`,
  `mv_anchor_date`, `mv_t1_eur`..`mv_t3_eur`
* destination only — `transfer_evidence`, `gap`, `is_return`, `within_season_datable`,
  `src_order_inferred`, `dst_order_inferred`, `dst_minutes`, `dst_matches`

Full per-dataset schemas: `validation/v01_schemas.csv`. Column-level missingness for all 5,313 metric
columns: `validation/v01_missingness.csv`. Value ranges: `validation/v01_ranges.csv`.

### D.3 Missingness

| objective | single-season | multi-season |
|---|---|---|
| classification A | 0.83% | 33.85% |
| classification B | 0.86% | 43.00% |
| market value | 1.32% | 26.11% |
| destination performance | 3.95% | 34.33% |

The multi-season figures are dominated by **structural** absence — an observation at depth 2 has no
`s3`, `s4` or `s5` — not by genuine gaps in measurement. The two are distinguishable in every dataset,
because a structurally absent slot has an empty `slot_s{k}` while a genuinely missing measurement has a
populated `slot_s{k}` and a false `avail_`. Nothing was imputed and no observation was removed for
missingness.

---

## E. Validation and reconciliation

`validation/v01_validate.py` reads every dataset back from disk — not from the frames that produced
them — and runs §9.1 to §9.8. **34 checks pass, 0 fail, 22 report a measured quantity.** Full results in
`validation/v01_checks.csv`.

| section | what passed |
|---|---|
| 9.1 | the shared population and all four positional counts reproduce exactly; 78 of 122 construction checks against a published figure MATCH |
| 9.2 | 32 datasets on disk; zero duplicate observation keys in any objective; zero observations shared between the two settings of a cell; multi-club seasons preserved |
| 9.3 | every approved metric column present in all 32 datasets; **no column whose name matches an operational or engineered pattern**; percentages within 0–100; signed metrics legitimately signed |
| 9.4 | market value — slot s1 *is* the anchor season and no history slot reaches it; destination — no destination season precedes its source, none outside the gap rule, no history slot at or after the source season; classification — no history slot at or after the newest input season |
| 9.5 | Version A labels agree with the frozen file on every row and never vary across depths; every +1y log target recomputes from its two valuations; every sampled destination target equals the destination spell's own value; no admitted arrival under 900 minutes on the club spell |
| 9.6 | 5,313 metric columns measured; no column entirely empty; nothing imputed |
| 9.7 | no player on both sides within a group, inside a dataset, or between the two settings of a cell |
| 9.8 | all 32 row counts on disk match the manifest; all 45 artifacts fingerprinted with byte size and SHA-256 |

**Reconciliation.** 122 construction checks carry a published reference figure: **78 MATCH, 44 DIFF**,
all listed with their difference and percentage in `validation/v02_reconciliation.csv`. Of the 44:
**24** belong to the destination objective and are accounted for in §F.3–F.7; **10** are market-value
counts, of which 8 are population figures within ±0.7% and one is the window-key artefact of §F.2;
**8** are the Version B Elite and Regular counts of §F.8, within ±1.5%; **1** is the valuation-cell
difference of −0.07%; and **1** is the single-spell arithmetic slip of §C.1.

**Split.** 79,195 player assignments across two groups — one shared across Version A and Version B,
one shared across market value and destination performance. The realised observation-level test share
runs from 0.1725 to 0.2095 across the 32 datasets (mean 0.1931); it sits below 0.20 in the
classification cells because the assignment is on the player and classification players carry several
observations each.

---

## F. Cases that need a decision, and the readiness conclusion

The brief requires that an unresolved case be quantified, investigated and reported rather than
resolved independently. Nine such cases arose. **F.1 and F.2 are corrections to the methodology;
F.3 to F.7 affect the destination-performance datasets and are the reason those eight are not
designated final; F.8 and F.9 are quantified residuals that need no decision.**

### F.1 Version A's class counts in §5.2 are wrong by one player

§5.2 and the Stage 1 brief both state **Superstar 74 / Elite 373 / Regular 1,654**, and §5.2 attributes
373/1,654 to the frozen label file and 374/1,653 to `PROTOCOL.md`. Every artifact says the opposite:

| source | Superstar | Elite | Regular |
|---|---|---|---|
| `verify_q1_player_level.csv` — the frozen label file | 74 | **374** | **1,653** |
| `build_pre_model_raw_datasets.py` — its own `EXPECTED_Q1` | 74 | **374** | **1,653** |
| `e01_pool_audit/class_distribution.csv` | 74 | **374** | **1,653** |
| `VERIFY_Q1.py` — its own assertions | 74 | **374** | **1,653** |
| this stage's independent re-run | 74 | **374** | **1,653** |

The re-run agrees with the frozen file on all 2,101 players individually. **Recommendation: correct
§5.2 to 74 / 374 / 1,653 and delete its parenthetical, which has the two sources the wrong way round.**
Nothing in the datasets changes — they already carry the frozen labels.

### F.2 Three competition-seasons are served by two exports each

`season_windows.csv` is keyed on the **file**. Three competitions carry both a European-format and a
calendar-format export for the same season label — **Argentina LPF 2016, Argentina Primera Nacional
2016 and V.League 1 2023**, the seasons in which those leagues changed calendar. A `(competition,
season)` key silently collides and attaches the wrong window. 2,745 spells sit in the affected exports.
The chain now keys on the file, after which the window inference reproduces all 631,646 published
windows (it previously reproduced 629,678).

This also explains a published figure: §4.4's 14 rejected +1y targets, whose source season ended at or
before the anchor's, now measures **0** — and must, because with a label difference of exactly one year
a genuine violation is impossible unless a window is misattached. §2.4 anticipates a format change but
not two exports sharing one label. **Recommendation: note the file-keyed rule in §2.4 and record that
the 14 is a window-key artefact.**

### F.3 §3.4's within-season rule and §3.3's within-season count cannot both hold

§3.4 says within-season observations are restricted to the 84.39% that carry a Transfermarkt date, of
**12,988** usable candidates — that is **10,961** datable candidates. §3.3's primary population
nevertheless contains **13,318** within-season arrivals, more than the candidate pool the same section
defines. Both readings were therefore carried, counted and saved, and neither was chosen:

| reading | within-season arrivals | primary population (with an eligible source season) |
|---|---|---|
| **A** — the literal §3.4 text, undatable moves dropped | 2,543 | **101,284** (−4.3% against 105,855) |
| **B** — every within-season arrival admitted | 10,433 | **109,174** (+3.1% against 105,855) |

The datasets were built on **reading A**, because it is what the approved text says. Switching to B is
one filter — `within_season_datable` is saved on every arrival — and recovers 7,890 observations.
**Decision needed: A or B.** B reconciles better; A is what the methodology currently states.

### F.4 The destination positional distribution cannot reconcile under the approved mapping

| | GK | DEF | MID | FWD / ATT |
|---|---|---|---|---|
| published §3.3 | 6,350 | 39,264 | 20,867 | 39,374 |
| this stage, under the approved §2.5 mapping | 7,793 | 46,038 | 37,159 | 34,727 |

The MID excess (+16,292) and the forward shortfall (−4,647) are a mapping difference, not a population
difference: the published row uses the **operational** grouping, which sends wide attacking midfielders
(`LAMF`, `RAMF`) and wingers to ATT, while the approved §2.5 academic mapping places `LAMF` and `RAMF`
in MID. The brief requires the approved mapping, so this row cannot be reconciled without abandoning
it. **Recommendation: accept the approved mapping and mark §3.3's positional row as operational.**

### F.5 The club-name normalisation that decides datability and evidence is not specified

Transfer evidence and within-season dating both depend on matching Wyscout club names to Transfermarkt
club names, and no normalisation is prescribed. The implementation used here (accent folding,
punctuation removal, a documented stop-list of club-form tokens, and the removal of status
pseudo-clubs) produces:

| | observed | published |
|---|---|---|
| datable share of §3.4's usable candidates | 67.87% | 84.39% |
| verified share of the primary population | 28.0% | 15.8% |
| exact-pair rate, gap 1 → gap 5+ | 28.4% → 4.3% | 15.5% → 2.2% |

The published verified level is explicitly described as a lower bound, and the **gradient** — the claim
that actually carries the methodological weight — reproduces. But the datable share drives §F.3's
reading A, so the normalisation is not cosmetic. **Decision needed: approve this normalisation, or
supply the one the published figures used.**

### F.6 Destination arrivals whose source season is not an eligible player-season

21,308 arrivals (15.4%) have a source season that does not meet the §2.6 eligibility rule, so not even
slot `s1` can be populated from the eligible panel. Requiring an eligible source season is what brings
the count to 101,284 (reading A) or 109,174 (reading B); without it the counts are 117,829 and 125,719.
§3 does not state the requirement. **Recommendation: state it, since the representation cannot exist
without it.**

### F.7 Two smaller destination questions

* **The ≥900-minute base.** The condition is applied to the destination club spell across all observed
  competitions. Measured instead within the 131-competition scope alone, **11** admitted spells fall
  short, because part of their minutes came from a competition outside it. §3.1 does not say which base
  it intends.
* **The mixed grain of the multi-season slots** (§D.1). Slot `s1` is a club spell and `s2..s5` are
  player-seasons. This follows from §3.4 but is not stated as a slot convention in §6.3.

### F.8 Residuals that need no decision

* **Version B Elite counts** run +3 / +6 / +8 / +2 above the published figures (0.4%–1.5%) while every
  population, every Superstar count and Version A's whole distribution reproduce exactly. No producer
  script for the published Version B figures is retained anywhere in the research tree, so the residual
  cannot be traced further; it is recorded.
* **Market value** differs by +0.56% to +0.69% throughout, uniformly in one direction, consistent with
  the identity re-keying residue.
* **The senior universe** is 755,345 player-seasons against §3.4's 758,622 (−0.43%), and its multi-club
  share 7.08% against 6.87%.
* **One Version B player** (of 3,755) carries no canonical key in the in-scope spell table and is absent
  from the datasets, which hold 3,754.
* **1,190 players** sit on different sides of the 80/20 line between the classification group and the
  serving group. The two are independent populations with independent assignments, and §8 requires
  consistency within a family and across settings, which holds in every dataset.
* **The positional career-carry.** 363 eligible player-seasons (0.085%) take their position from the
  career-carry step and 320 of those (0.075%) import a *later* season's resolution — exactly the case
  §6.3.2 asks to be examined against the data. No positional completion rule was introduced.

---

## Readiness conclusion

**Ready for the next stage, with one exception.**

* **classification_A — 8 datasets — final.** The frozen population, clock, window and labels are
  reproduced exactly and agree with the frozen file on every player.
* **classification_B — 8 datasets — final.** Every population, every Superstar count and the positional
  distribution reproduce exactly; the Elite residual is 0.4%–1.5% and is recorded.
* **market_value — 8 datasets — final.** The anchor and three horizon populations reconcile within
  0.7%, the targets recompute exactly from their valuations, and the correspondence condition holds on
  every row.
* **destination_performance — 8 datasets — constructed and validated, NOT final.** They pass every
  validation check and are usable as they stand, but §F.3, §F.5 and §F.6 each change the population,
  and §F.4 and §F.7 change how it should be described. These eight should not be treated as final until
  those are decided.

The scripts ran successfully, which is not the claim being made here. The claim is that the datasets
were read back from disk, their populations reconciled against the published references figure by
figure, their targets recomputed from source, their temporal boundaries tested in both directions and
their split proved player-grouped — and that where the approved methodology does not determine an
answer, the alternatives were quantified and brought here rather than decided.
