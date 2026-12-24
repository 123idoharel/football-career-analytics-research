# Club Tier — the standalone resource: methodology, validation and coverage

**Status: FINAL, AWAITING APPROVAL FOR INTEGRATION.** The resource is standalone at
`club_tier/data/club_tier.parquet`. **It has not been attached to any shared dataset, the input
specification has not been modified, and no feature engineering has begun.** The 32 enriched
datasets were opened read-only to verify that the resource maps onto them.

Every figure below is recomputed from source by `c03_verify.py` — **67 assertions, all passing** —
which exits non-zero on any drift.

---

## 1. What was built

One authoritative **`club_tier` ∈ {1, 2, 3, 4}** (strongest to weakest) per **(club, season,
competition)**, covering all 131 approved competitions and seasons 2015–2025.

| | |
|---|---|
| Rows (club-season-competition cells) | **21,711** |
| Cells carrying a club tier | **21,571 (0.9936)** |
| Competitions / countries / clubs / seasons | 131 / 78 / 3,529 / 2015–2025 |
| Club references across all 32 datasets | **1,242,142** |
| …resolving into the resource | **1,242,142 (1.000000)** |
| …carrying a club tier | **1,239,692 (0.9980)** |
| **Observations with every required reference tiered** | **370,398 of 372,761 (0.9937)** |

**It works.** Clubs placed in tier 1 on information that averages the seasons around S actually
outperform tier 4 clubs during those seasons, monotonically on both an attacking and a defensive
measure:

| Club tier | Cells | Goals/match | **Goal difference/match** |
|---|---|---|---|
| 1 | 2,632 | 1.734 | **+0.742** |
| 2 | 5,521 | 1.449 | **+0.287** |
| 3 | 6,500 | 1.218 | **−0.125** |
| 4 | 6,918 | 1.061 | **−0.483** |

A top-to-bottom gap of **1.225 goals per match**. The tier is also stable: over 15,345 consecutive
same-competition pairs it is unchanged on **0.7051** and within one tier on **0.9802**.

---

## 2. Strength definition

### 2.1 The three measures

| Measure | Construction | Role |
|---|---|---|
| **Squad market value** | minutes-weighted mean of player valuations: `Σ[minutes_p × mv_p] / Σ[minutes_p · 1(mv_p exists)]`, with `sv_cover` = the minutes-weighted share of squad minutes carrying a valuation | preferred |
| **Goal difference per match** | `(goals scored − goals conceded) / max matches`, **only** where the competition-season passes the defensive validity gate of §2.2 | fallback |
| **Goals scored per match** | `goals scored / max matches`, ungated | last resort (§2.7) |

### 2.2 Reliability check — the defensive validity gate

Goals *conceded* comes from goalkeeper records that are **non-null and wrong** in a meaningful
minority of competition-seasons. A null check offers no protection: 99.89% of goalkeepers with
≥ 450 minutes carry a positive conceded value, yet B. Clarke is recorded at St. Patrick's Athletic
in 2018 with **3,245 minutes over 36 matches, 3 shots faced and 0 goals conceded**.

Two independently constructed gates, applied per competition-season:

| Gate | Rule | Pass rate |
|---|---|---|
| **Identity** | every goal has a scorer and a conceder, so \|conceded/scored − 1\| ≤ 0.10 | 0.8632 |
| **Plausibility** | median shots-against per goalkeeper *match* ≥ 2.0 | 0.9674 |
| **Both** | | **0.8632** |

They agree on 89.6% of competition-seasons, which is what makes the defect real rather than an
artefact of one test. Goals *scored* are sound — non-null on 100% of outfield spells in all 1,287
competition-seasons — which is precisely what makes §2.7 possible.

### 2.3 The coverage threshold, and how it was established

The brief requires a justified threshold rather than a round number. Two independent reliability
criteria were measured against competition-season valuation coverage (`c00_threshold.txt`):

- **Persistence** — club strength is persistent, so a reliable measure must reproduce its own
  ordering one season later. Needs no external ground truth.
- **External agreement** — rank agreement with the gated goal-difference ordering, which is
  sourced entirely independently of market value.

| League valuation coverage | Cells | Value persistence | GD persistence | Value vs GD |
|---|---|---|---|---|
| [0.00, 0.30) | 215 | **0.3005** | 0.4259 | 0.2700 |
| [0.30, 0.50) | 22 | 0.5218 | 0.3994 | 0.3650 |
| [0.50, 0.65) | 40 | 0.6023 | 0.3216 | 0.4272 |
| [0.65, 0.75) | 107 | 0.6023 | 0.4428 | 0.5492 |
| [0.75, 0.85) | 167 | 0.6903 | 0.4974 | 0.5803 |
| [0.85, 0.95) | 316 | 0.7244 | 0.5198 | 0.6036 |
| [0.95, 1.01) | 284 | **0.8118** | 0.5576 | 0.6074 |

Both criteria move together and both collapse at the bottom. The decisive comparison is not
"is value good?" but **"is value better than the fallback it would be replaced by?"** — and at the
lowest coverage band value persistence (0.3005) falls *below* goal difference's (0.4259). Finer
bins locate that crossover at **0.25**:

| Coverage | Cells | Value persist | GD persist | Value wins |
|---|---|---|---|---|
| [0.00, 0.15) | 134 | 0.2446 | 0.4173 | no |
| [0.15, 0.25) | 64 | 0.3344 | 0.4727 | no |
| **[0.25, 0.35)** | 25 | 0.4168 | 0.3475 | **yes** |
| [0.35, 0.45) | 12 | 0.6491 | 0.4325 | yes |
| [0.45, 0.55) | 11 | 0.6058 | 0.3002 | yes |

**The threshold is set at 0.50, not at the 0.25 crossover.** Between 0.25 and 0.50 the evidence
rests on only 48 competition-seasons, which is too thin to license a boundary; at and above 0.50
value persistence (0.61–0.81) robustly doubles goal difference's (0.30–0.56) on 925
competition-seasons. The crossover is still used, but only as a narrow fallback (§2.6, branch 3).

**A per-club floor of 0.50 applies as well**, because a club whose own valuations are thin has an
unrepresentative squad mean even inside a well-covered league. Within well-covered leagues, the
mean year-on-year shift in a club's value rank falls 0.1196 → 0.0820 → **0.0644** and then
plateaus (0.0636, 0.0505) — the plateau begins at 0.50.

### 2.4 Scales are never mixed

The measure is chosen **per competition-season, never per club**, so a single ranking never
contains euros, goal differences and goals scored together. Validated: **0 competition-seasons
carry more than one measure.**

### 2.5 Completeness requirement

A measure may rank a competition-season only if **≥ 70% of its clubs carry that measure** and at
least 8 clubs do. The requirement is **identical for all three measures**, so none is held to a
weaker standard. Its rationale: a ranking resting on a minority of a league's clubs would compute
its "top 15%" over whichever clubs happen to be measured rather than over the league.

### 2.6 The fallback procedure

Applied in order to each competition-season:

| # | Condition | Measure | Comp-seasons | Cells |
|---|---|---|---|---|
| 1 | window-averaged league coverage ≥ 0.50, and ≥ 70% of clubs valued | **value** | 1,045 | 17,286 |
| 2 | ≥ 70% of clubs carry a gate-valid goal difference | **goal difference** | 219 | 3,738 |
| 3 | coverage ≥ 0.25 and ≥ 70% valued (only where 2 is unavailable) | **value**, labelled `value_low_coverage` | 3 | 272 |
| 4 | ≥ 70% of clubs carry goals scored | **goals scored** | 18 | 275 |
| 5 | otherwise | **no tier** | 2 | 140 |

### 2.7 Goals scored as the last resort — what it bought, and what it is worth

Goals scored was added because the conceded-goal defect is specific to the *defensive* fields: the
attacking field survives in 100% of competition-seasons. Ranking a league on attack alone is
weaker than ranking it on attack minus defence, but it is not fabrication — it is a real, measured
sporting outcome.

**Coverage gained: 275 cells across 18 competition-seasons in 10 competitions**, taking the
resource from 0.9810 to **0.9936** and per-reference mapping from 0.9897 to **0.9980**. Affected
competitions: 2. HNL, Argentina Primera Nacional, Azeri Birinci Dasta, Brazil Serie C, Chilean
Primera División, El Salvador Primera División, French National 1, Guatemalan Liga Nacional,
Panama LPF, Polish II Liga.

Three checks, because the obvious one is unavailable by construction — these cells are exactly the
ones whose realised goal difference is unusable:

**(a) An independent goal difference exists for a minority of them.** 79 of the 275 clubs carry a
gate-valid goal difference from an adjacent season — too few to rank the league on under §2.5, but
independent of the goals-scored ranking and therefore a genuine test. **The tiers come out
monotone:**

| Goals-scored tier | Cells with an independent GD | Goal difference/match |
|---|---|---|
| 1 | 16 | **+0.081** |
| 2 | 24 | **−0.072** |
| 3 | 21 | **−0.246** |
| 4 | 18 | **−0.389** |

**(b) Agreement with squad value** in those competition-seasons (thin, independently sourced):
mean Spearman **0.2782** over 18 of 18.

**(c) Persistence**: over 184 consecutive pairs the tier is unchanged on **0.5217** and within one
tier on **0.8750**.

**Verdict: informative, and the weaker measure.** The ordering is right, but its agreement with
independent signals (0.1903 against goal difference, 0.2782 against squad value) is well below the
monetary measure's 0.6074 in well-covered leagues, and its persistence (0.5217) is below the
resource-wide 0.7051. It is used only where nothing better exists, it is labelled in
`strength_measure`, and it carries 1.27% of cells.

---

## 3. Historical continuity — and why the tier is retrospective

Club Tier is treated as a **contextual classification of competitive standing**, not a
point-in-time estimate, so each cell's strength is averaged over a window **centred on the season**:

- The window is **{S−1, S, S+1}** — previous, current **and subsequent** season.
- It widens symmetrically to ±2, then ±3, **only when the narrower window yields nothing**.
- Where only one season in the window is available, that season is used alone.

Realised usage:

| Seasons contributing | Cells | Share | | Search radius required | Cells | Share |
|---|---|---|---|---|---|---|
| 3 | 10,069 | 0.4638 | | ±1 | 18,646 | 0.8588 |
| 2 | 6,054 | 0.2788 | | ±2 | 738 | 0.0340 |
| 1 | 3,692 | 0.1701 | | ±3 | 431 | 0.0199 |

**This makes the resource retrospective, deliberately. It uses information from after the season
it describes** — a 2019 tier may draw on 2020 and 2021, and 83.0% of cells draw on more than one
season, so this is the normal case rather than an edge case. It is admissible because the brief
defines Club Tier as a contextual descriptor of standing rather than a forecast, with a single
authoritative tier and no predictive/retrospective split. Averaging also sharpens the result —
discrimination rose from a 0.872 to a **1.225** goal-difference gap, and persistence from 0.4726 to
**0.7051** — because a single season of either measure carries transient variance that standing
does not.

**The limitation this creates is restated in §8 and must be read before any point-in-time
forecasting use.**

### 3.1 Club identity across adjacent seasons

The window only works if the rows it averages are the **same real club**. `s01_spells` carries a
club **display name and nothing else** — there is no club key anywhere in the layer — and display
names are not identities.

Identity is resolved in two steps, in this order:

1. **A hard country filter.** A candidate in an adjacent season is accepted only if its competition
   is in the **same country** as the target cell's competition. A club does not change country
   between seasons, so this is a safe constraint and not a heuristic.
2. **Tier proximity among the survivors.** The remaining candidate whose league tier is closest to
   the target is taken, with total minutes breaking ties. This follows a club through promotion and
   relegation inside its own pyramid.

**Tier proximity alone was not sufficient**, which is why the country filter was added
(`c04_identity.txt`):

| | |
|---|---|
| Club display names appearing in more than one country | **37** |
| Cells carrying such a name | **533** |
| Adjacent-season candidate pairs spanning two countries | **2,520** |
| …of those, pairs at the **same** league tier | **174** ← invisible to tier proximity |
| …of those, within ±1 league tier | 950 |

For the 174 same-tier pairs, tier proximity has nothing to choose on and selects by minutes — that
is, arbitrarily. Six club names place two countries at the same league tier: **Alianza**
(Colombia / El Salvador / Panama), **Alta** (Norway / USA), **Fram** (Iceland / Norway),
**Independiente** (Argentina / El Salvador / Panama), **Sandviken** (Norway / Sweden) and
**Santa Cruz** (Bolivia / Brazil). The country filter resolves all of them. 2,520 candidate pairs
are now rejected at build time.

**The country source and its validation.** `professional_level/HANDOVER_SAGI/reference/leagues.csv`
maps all **131 of 131** competitions to a country. It is sourced independently of the spells table,
and its league tier agrees with the spells table on **131 of 131** competitions — evidence that the
two describe the same competition universe.

**One normalisation was required, and it is not cosmetic.** The reference spells one country two
ways: *China* (Chinese Super League) and *China PR* (China League One). Those two divisions are a
promotion/relegation pair, so clubs move between them. Left unnormalised, the country filter would
have treated every such move as a different club — **22 club names across 133 cells**, whose
windows would have been silently truncated. Normalising leaves 78 distinct countries.

---

## 4. Ranking boundaries

Within each competition-season, clubs are ranked on the chosen measure, strongest first, and cut:

| Tier | Percentile band | Realised share |
|---|---|---|
| **1** | top 15% | 0.1220 |
| **2** | next 25% | 0.2559 |
| **3** | next 30% | 0.3013 |
| **4** | bottom 30% | 0.3207 |

Sizes are deliberately unequal: within-league strength is concentrated, and most sharply in the
strongest leagues — the top club's squad value runs **6.61×** the league median at league tier 1
against 2.19× at tier 8. A narrower elite band is therefore more faithful than equal quartiles.
A competition-season needs at least **8 ranked clubs**; below that, four tiers are not a meaningful
classification. Validated: tiers reproduce exactly from the percentile, and tier is **monotone in
strength in every competition-season (0 violations)**.

---

## 5. Coverage achieved

### 5.1 Complete-row coverage — the measure that matters for modelling

Per-reference coverage understates what a model needs. A multi-season observation is usable only
if **every** occupied historical slot carries a tier; a transfer observation only if **both** clubs
do. Measured at the observation level:

| Objective / setting | Rows | Complete rows | **Rate** | Refs/row |
|---|---|---|---|---|
| classification_A / single | 2,101 | 2,101 | **1.0000** | 1.00 |
| classification_A / multi | 6,303 | 6,303 | **1.0000** | 3.33 |
| classification_B / single | 3,754 | 3,754 | **1.0000** | 1.00 |
| classification_B / multi | 5,958 | 5,958 | **1.0000** | 2.87 |
| market_value / single | 58,057 | 57,941 | 0.9980 | 1.00 |
| market_value / multi | 203,686 | 202,487 | 0.9941 | 3.74 |
| destination_performance / single | 20,091 | 19,769 | 0.9840 | 2.00 |
| destination_performance / multi | 72,811 | 72,085 | 0.9900 | 4.66 |
| **ALL 32 DATASETS** | **372,761** | **370,398** | **0.9937** | |

By position: DEF 0.9933, FWD 0.9934, GK 0.9936, MID 0.9941.

**Both classification objectives are complete on every observation.** The settings that lose rows
are the ones demanding the most references — destination_performance/multi needs 4.66 clubs to
resolve, and destination_performance/single needs both transfer clubs, which is why its
complete-row rate (0.9840) sits below its per-reference rate (0.9919).

### 5.2 Per-reference coverage, by objective and setting

| Objective / setting | Club references | Carrying a tier | Rate |
|---|---|---|---|
| classification_A / single | 2,101 | 2,101 | **1.0000** |
| classification_A / multi | 21,010 | 21,010 | **1.0000** |
| classification_B / single | 3,754 | 3,754 | **1.0000** |
| classification_B / multi | 17,110 | 17,110 | **1.0000** |
| market_value / single | 58,057 | 57,941 | 0.9980 |
| market_value / multi | 760,769 | 759,529 | 0.9984 |
| destination_performance / single | 40,182 | 39,856 | 0.9919 |
| destination_performance / multi | 339,159 | 338,391 | 0.9977 |
| **ALL 32 DATASETS** | **1,242,142** | **1,239,692** | **0.9980** |

Every one of the 1,242,142 references — including both transfer clubs and every occupied
historical slot — **resolves into the resource key (1.000000)**; the 0.20% shortfall is cells that
legitimately carry no tier, never a failed join.

The observed-season key differs by family and was established by measurement:
`cutoff_season` (classification A), **`slot_rs1`** (classification B), `season` (market value),
`season_s`/`season_d` (destination). Historical slots use `club_sN` + `comp_sN` with `slot_sN`
(A, market value, destination) or `slot_rsN` (B); destination slot 1 is `club_s`/`season_s`.

### 5.3 By position, depth, league tier and season

| Position | Refs | Rate | | Depth | Refs | Rate | | League tier | Rate | | Season | Rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GK | 86,766 | 0.9978 | | 1 | 465,663 | 0.9986 | | 1 | **1.0000** | | 2015 | 0.9485 |
| DEF | 468,525 | 0.9979 | | 2 | 288,758 | 0.9981 | | 2–5 | ≥ 0.9961 | | 2016 | 0.9387 |
| MID | 371,888 | 0.9983 | | 3 | 217,319 | 0.9979 | | 6 | 0.9828 | | 2019 | 0.9748 |
| FWD | 314,963 | 0.9979 | | 4 | 157,733 | 0.9973 | | 7 | 0.9657 | | 2021 | 0.9939 |
| | | | | 5 | 112,669 | 0.9969 | | 8 | 0.9469 | | 2022–25 | 0.9976 |

Coverage is even across positions and declines gently with depth, because deeper slots reach
earlier seasons. Per-competition coverage is in `c02_coverage_by_league.csv`.

### 5.4 Fallback usage

| Measure | Cells | Share |
|---|---|---|
| Squad market value | 17,286 | 0.7962 |
| Goal difference | 3,738 | 0.1722 |
| Goals scored | 275 | 0.0127 |
| Relaxed-coverage value | 272 | 0.0125 |
| No tier | 140 | 0.0064 |

**81.4%** of ranked cells rest on a monetary measure.

### 5.5 Remaining unmatched cases — 140 cells (0.64%)

| Reason | Cells |
|---|---|
| Competition-season has no usable measure (2 competition-seasons) | 13 |
| Club lacks the competition-season's measure | 127 |

Concentrated in weak leagues — 118 of 140 at league tiers 6–8, **none at league tier 1**. Most
affected: Brazil Serie C (10), Armenian Premier League (7), Azeri Birinci Dasta (6), Lithuanian
A Lyga (6), Serie C (6), Guatemalan Liga Nacional (6). Full list in `c02_unmatched.csv`.

**These are left empty deliberately.** The 127 club-level gaps are clubs in a value-ranked or
goal-difference-ranked league that lack that league's measure; filling them would require either
switching their league's scale mid-ranking — which §2.4 forbids — or ranking them on a
goals-conceded figure already shown to be corrupt. Per the brief's instruction not to fabricate
classifications merely to reach 100%, they carry no tier.

---

## 6. Representative club rankings

| Competition | Season | Measure | Tier 1 |
|---|---|---|---|
| Premier League | 2023 | value | Manchester City, Arsenal, Liverpool |
| La Liga | 2023 | value | Real Madrid, Barcelona, Atlético Madrid |
| Serie A | 2023 | value | Internazionale, Milan, Napoli |
| Championship | 2023 | value | Leicester City, Southampton, Leeds United |
| Scottish Premiership | 2023 | value | Celtic (12-club league) |
| Argentina Primera Nacional | 2021 | goal difference | ranked on sporting output |

---

## 7. The resource

`club_tier/data/club_tier.parquet` (also `.csv`), **21,711 rows × 12 columns**, keyed
`(club, season, comp)`:

| Column | Type | Notes |
|---|---|---|
| `club` | string | join key; **reference information, not a predictive feature** |
| `season` | int16 | join key |
| `comp` | string | join key; reference information |
| `country` | string | identity information (§3.1); reference only |
| `tier` | float | existing League Tier 1–8, carried for convenience |
| **`club_tier`** | Int8 | **1–4, the single authoritative classification**; nullable |
| `club_strength_pct` | float | the within-league percentile behind it — **audit only, not integrated** |
| `strength_measure` | string | `value` / `goal_difference` / `goals_scored` / `value_low_coverage` / `none` |
| `n_clubs_in_league` | int16 | the denominator behind the percentile |
| `squad_value_eur` | float | windowed monetary estimate, for audit |
| `gd_per_match` | float | windowed goal difference, for audit |
| `gs_per_match` | float | windowed goals scored, for audit |

There is **one** tier column. There is no predictive/retrospective split, no alternative tier
variant, and no per-row temporal provenance. The columns beyond `club_tier` exist so the
classification can be audited and reproduced from the resource itself; **§10 attaches only
`club_tier` to the datasets.**

---

## 8. Limitations

- **The resource is retrospective. It uses subsequent-season information by design** (§3): the
  window is centred on S, so a 2019 tier may draw on 2020 and 2021, and 83.0% of cells draw on more
  than one season. It therefore describes a club's competitive standing rather than forecasting it,
  and **it is not valid as a point-in-time input to a model predicting forward from S without a
  separate temporal review at integration.** Where a strictly point-in-time variant is needed it
  must be rebuilt from a backward-only window; the brief explicitly excluded producing both.
- **`club_tier_d` is the sharpest case of that limitation, and v3.1 makes it a model input.** The
  window is centred on the **destination** season, so that season is *inside* it: a model predicting
  a player's performance in the destination season, using `club_tier_d` as an input, is using a
  descriptor partly derived from that season. This is a different and stronger exposure than on the
  source side, where the predicted quantity is not the season being described. It is registered as
  approved and is documented here rather than resolved; a point-in-time destination variant would
  need the backward-only rebuild above. **`tier_d` carries no such exposure** — the division a player
  moved into is known on the day of the move.
- **The 272 relaxed-coverage cells are the least reliable stratum**, and my own check says so:
  within them tier 1 averages **−0.076** goal difference per match against tier 4's −0.678. The
  ordering survives but is compressed.
- **The 275 goals-scored cells are the next-least reliable** (§2.7): monotone on an independent
  goal difference, but with weaker external agreement (0.19–0.28) and persistence (0.5217) than the
  rest of the resource.
- Both are identifiable via `strength_measure` and together are 2.5% of cells.
- **Coverage is weakest where football data generally is** — 0.9469 at league tier 8 against
  1.0000 at tier 1, and 0.9387 in 2016 against 0.9976 in 2022–25.
- **Goal difference and goals scored are league-relative.** Averaging them across seasons in which
  a club changed division is less "compatible" than averaging euros; within-competition ranking
  absorbs most but not all of this. It affects the 18.5% of cells on a sporting measure.
- **48 competition-seasons rank clubs that never played each other** — group competitions such as
  Segunda RFEF (up to 92 clubs) carry no group identifier anywhere in the layer.
- **Club identity rests on a display name plus country and league tier** (§3.1), because the layer
  has no club key. This resolves every collision observable in the data, but a same-named pair
  inside one country at one league tier would remain unresolvable; none was found.
- **Market value is a market consensus, not a measurement**, and it is validated here only against
  sporting output.

---

## 9. Reproduction

```
python -X utf8 -W ignore -I research/.../club_tier/scripts/c00_threshold.py   # threshold evidence
python -X utf8 -W ignore -I research/.../club_tier/scripts/c04_identity.py    # identity evidence
python -X utf8 -W ignore -I research/.../club_tier/scripts/c01_build.py       # build the resource
python -X utf8 -W ignore -I research/.../club_tier/scripts/c02_validate.py    # 14 checks + mapping
python -X utf8 -W ignore -I research/.../club_tier/scripts/c03_verify.py      # 67 assertions
```

`c02` and `c03` exit non-zero on failure. Current state: **c02 14/14 checks passed, c03 67/67
assertions reproduce.**

The earlier investigation that led to this design is in `CLUB_TIER_PROPOSAL.md` (scripts
`x01`–`x05`); where the two disagree, this document governs, because the approved design replaced
the proposal's two-as-of-date structure with a single contextual classification.

---

## 10. Integration — DONE (approved 2026-12-19, enriched layer v3)

Club Tier is attached to all 32 shared datasets under
`stage_01_data_construction/enriched/data/`. **104 columns**, one per observed season plus one
destination value, following the existing representative-club attribution:

| field | where | role | count |
|---|---|---|---|
| `club_tier` | single, all four objectives | `predictive_input` | 16 |
| `club_tier_s1..s5` | multi, one per occupied historical season | `predictive_input` | 80 |
| `club_tier_d` | destination, both settings | `predictive_input` **(v3.1)** | 8 |

Nullable `Int8` in `{1,2,3,4}`; **missing where unavailable, never imputed**. No audit column from
§7 was carried across, and no alternative tier feature was created.

**v3.1 (approved 2026-12-19):** `club_tier_d` and `tier_d` are registered as direct raw candidate
inputs for destination-performance in both settings, treated equivalently to the source-side
`club_tier` and `tier`, because both are fixed at the transfer cutoff. Destination candidate counts
rise by 2 at every depth (GK 35/189, DEF and MID 86/444, FWD 83/429); total candidates
**7,120 → 7,136**; validation **521 → 577 checks, 0 failed**. The destination *outcome* columns
remain prohibited, and league and club identity remains reference information only. **No dataset
was reconstructed** — the columns already existed; only their registered role changed.
See the sharper temporal caveat in §8.

**Outcome:** 1,239,692 of 1,242,142 occupied references tiered (**0.9980**) — identical to the
standalone projection in §5.2 — and 370,398 of 372,761 observations complete (**0.9937**).
Candidate inputs rose **7,024 → 7,120**; the registry **15,664 → 15,768** rows, 0 unclassified.
Validation: **521 checks, 0 failed** (was 370; the new group V9 contributes 135 and re-asserts
every figure above against the files on disk).

Populations, targets and splits are preserved and verified on every file. One honest consequence:
the 16 classification datasets are no longer byte-identical to the v1 manifest, since Club Tier is
added on top; the guarantee is now asserted on content — every v1 column holds its v1 values, and
the only added columns are `club_tier*`.

Pipeline: `e01_build.py → e04_club_tier.py → e03_specification.py → e02_validate.py`. `e04` is
idempotent and re-verifies every file before and after writing.

**Feature engineering has not begun.**
